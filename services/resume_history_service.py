
import re

from pathlib import Path

from database.resume_repository import (
    save_resume_analysis,
    get_resume_history,
    get_resume_analysis,
    delete_resume_analysis,
    get_resume_statistics
)

from database.resume_repository import (
    get_latest_ats_score
)

# Prepare analysis data for database storage
def prepare_resume_record(
    extraction,
    analysis,
    file_hash
):

    if not extraction.get("success"):

        raise ValueError(
            "Resume extraction is incomplete."
        )

    if not analysis.get("success"):

        raise ValueError(
            "Resume analysis is incomplete."
        )

    profile = analysis.get(
        "professional_profile"
    )

    if not profile:

        raise ValueError(
            "Professional profile is missing."
        )

    if not re.fullmatch(
        r"[a-fA-F0-9]{64}",
        file_hash or ""
    ):

        raise ValueError(
            "Invalid resume file fingerprint."
        )

    return {
        "file_name": Path(
            extraction["filename"]
        ).name,
        "file_type": extraction["file_type"],
        "file_hash": file_hash.lower(),
        "file_size": extraction["file_size"],
        "word_count": extraction["word_count"],
        "total_skills": analysis["total_skills"],
        "profile_coverage": (
            profile["coverage"]["percentage"]
        ),
        "extracted_text": extraction["raw_text"],
        "analysis": analysis
    }


# Save professional profile
def save_analysis(
    user_id,
    extraction,
    analysis,
    file_hash
):

    if not user_id:

        return {
            "success": False,
            "message": "Authentication is required."
        }

    try:

        record = prepare_resume_record(
            extraction,
            analysis,
            file_hash
        )

        analysis_id = save_resume_analysis(
            user_id,
            record
        )

        return {
            "success": True,
            "message": (
                "Resume analysis saved to your history."
            ),
            "analysis_id": analysis_id
        }

    except ValueError as error:

        return {
            "success": False,
            "message": str(error)
        }

    except Exception:

        return {
            "success": False,
            "message": (
                "Unable to save resume analysis. "
                "Check your database connection."
            )
        }


# Retrieve user resume history
def fetch_history(user_id):

    if not user_id:

        return {
            "success": False,
            "records": [],
            "message": "Authentication is required."
        }

    try:

        records = get_resume_history(user_id)

        return {
            "success": True,
            "records": records
        }

    except Exception:

        return {
            "success": False,
            "records": [],
            "message": "Unable to load resume history."
        }


# Retrieve individual analysis
def fetch_analysis(user_id, analysis_id):

    if not user_id:

        return {
            "success": False,
            "message": "Authentication is required."
        }

    try:

        record = get_resume_analysis(
            user_id,
            analysis_id
        )

        if not record:

            return {
                "success": False,
                "message": "Resume analysis not found."
            }

        return {
            "success": True,
            "record": record
        }

    except Exception:

        return {
            "success": False,
            "message": "Unable to retrieve analysis."
        }


# Delete saved analysis
def remove_analysis(user_id, analysis_id):

    if not user_id:

        return {
            "success": False,
            "message": "Authentication is required."
        }

    try:

        deleted = delete_resume_analysis(
            user_id,
            analysis_id
        )

        if deleted:

            return {
                "success": True,
                "message": (
                    "Resume analysis deleted successfully."
                )
            }

        return {
            "success": False,
            "message": "Resume analysis not found."
        }

    except Exception:

        return {
            "success": False,
            "message": "Unable to delete resume analysis."
        }


# Retrieve dashboard resume statistics
def fetch_statistics(user_id):

    if not user_id:

        return {
            "success": False,
            "message": "Authentication is required."
        }

    try:

        statistics = get_resume_statistics(
            user_id
        )

        return {
            "success": True,
            "statistics": statistics
        }

    except Exception:

        return {
            "success": False,
            "message": "Unable to load resume statistics."
        }


# Fetch latest stored ATS score
def fetch_latest_ats_score(user_id):

    try:

        return {
            "success": True,
            "record": get_latest_ats_score(
                user_id
            )
        }

    except Exception:

        return {
            "success": False,
            "message": (
                "Unable to retrieve ATS score."
            )
        }