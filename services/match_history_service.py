
import hashlib
import json
import logging

from services.compatibility_service import (
    is_valid_score
)

from database.match_repository import (
    save_job_match,
    get_job_matches,
    get_job_match,
    delete_job_match,
    get_job_match_statistics
)


LOGGER = logging.getLogger(__name__)


# Normalize job text for duplicate detection
def normalize_job_text(text):

    return " ".join(
        text.casefold().split()
    )


# Generate stable job fingerprint
def generate_job_hash(
    title,
    company,
    description
):

    payload = json.dumps(
        [
            normalize_job_text(title),
            normalize_job_text(company),
            normalize_job_text(description)
        ],
        ensure_ascii=False
    )

    return hashlib.sha256(
        payload.encode("utf-8")
    ).hexdigest()


# Normalize nullable score
def normalize_score(score):

    if score is None:
        return None

    if not is_valid_score(score):

        raise ValueError(
            "Invalid matching score."
        )

    return round(float(score), 2)


# Prepare report for database storage
def prepare_job_match_record(result):

    if not result or not result.get("success"):

        raise ValueError(
            "A completed comparison is required."
        )

    analysis_id = result.get(
        "resume_analysis_id"
    )

    if (
        isinstance(analysis_id, bool)
        or not isinstance(analysis_id, int)
        or analysis_id <= 0
    ):

        raise ValueError(
            "Valid saved resume required."
        )

    compatibility = result.get(
        "compatibility"
    )

    if not compatibility:

        raise ValueError(
            "Compatibility analysis required."
        )

    job = result.get(
        "job_analysis", {}
    )

    title = result.get(
        "job_title", ""
    ).strip()

    company = result.get(
        "company", ""
    ).strip()

    description = job.get(
        "cleaned_text", ""
    ).strip()

    if not title or len(title) > 150:

        raise ValueError(
            "Valid job title required."
        )

    if len(company) > 150:

        raise ValueError(
            "Company name is too long."
        )

    if not description or len(description) > 30000:

        raise ValueError(
            "Valid job description required."
        )

    company = company or "Not specified"

    evaluation = compatibility.get(
        "evaluation_type"
    )

    if evaluation not in {
        "full",
        "partial",
        "insufficient"
    }:

        raise ValueError(
            "Invalid evaluation type."
        )

    score = normalize_score(
        compatibility.get("score")
    )

    if evaluation == "insufficient":

        if score is not None:

            raise ValueError(
                "Insufficient evaluation must "
                "not have a compatibility score."
            )

    elif score is None:

        raise ValueError(
            "Compatibility score is missing."
        )

    lexical = result.get(
        "lexical_similarity", {}
    )

    semantic = result.get(
        "semantic_similarity", {}
    )

    return {
        "analysis_id": analysis_id,
        "job_title": title,
        "company": company,
        "job_description": description,
        "job_hash": generate_job_hash(
            title,
            company,
            description
        ),
        "keyword_score": normalize_score(
            result.get("keyword_match")
        ),
        "lexical_score": normalize_score(
            lexical.get("score")
            if lexical.get("success")
            else None
        ),
        "semantic_score": normalize_score(
            semantic.get("score")
            if semantic.get("success")
            else None
        ),
        "compatibility_score": score,
        "evaluation_type": evaluation,
        "result": result
    }


# Save job match
def save_match(user_id, result):

    try:

        data = prepare_job_match_record(
            result
        )

        match_id = save_job_match(
            user_id,
            data
        )

        if match_id is None:

            return {
                "success": False,
                "message": (
                    "Saved resume is unavailable."
                )
            }

        return {
            "success": True,
            "match_id": match_id,
            "message": (
                "Job comparison saved successfully."
            )
        }

    except ValueError as error:

        return {
            "success": False,
            "message": str(error)
        }

    except Exception as error:

        LOGGER.warning(
            "Job match save failed: %s",
            type(error).__name__
        )

        return {
            "success": False,
            "message": (
                "Unable to save job comparison."
            )
        }


# Fetch match history
def fetch_match_history(user_id):

    try:

        return {
            "success": True,
            "records": get_job_matches(
                user_id
            )
        }

    except Exception:

        return {
            "success": False,
            "message": (
                "Unable to load job match history."
            )
        }


# Fetch individual match
def fetch_match(user_id, match_id):

    try:

        record = get_job_match(
            user_id,
            match_id
        )

        if record is None:

            return {
                "success": False,
                "message": (
                    "Job comparison not found."
                )
            }

        return {
            "success": True,
            "record": record
        }

    except Exception:

        return {
            "success": False,
            "message": (
                "Unable to load job comparison."
            )
        }


# Remove saved match
def remove_match(user_id, match_id):

    try:

        deleted = delete_job_match(
            user_id,
            match_id
        )

        return {
            "success": deleted,
            "message": (
                "Job comparison deleted successfully."
                if deleted
                else "Job comparison not found."
            )
        }

    except Exception:

        return {
            "success": False,
            "message": (
                "Unable to delete job comparison."
            )
        }


# Fetch match statistics
def fetch_match_statistics(user_id):

    try:

        return {
            "success": True,
            "statistics": get_job_match_statistics(
                user_id
            )
        }

    except Exception:

        return {
            "success": False,
            "message": (
                "Unable to load matching statistics."
            )
        }
