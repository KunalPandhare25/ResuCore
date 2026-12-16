import json
import re
import hashlib

from datetime import datetime, timezone

from copy import deepcopy

from database.interview_repository import (
    save_interview_session,
    get_interview_history,
    get_saved_interview,
    delete_interview_session
)

from services.interview_performance_service import (
    build_interview_performance
)

from services.interview_session_service import (
    get_interview_statistics
)

from services.ai_interview_improvement_service import (
    STUDY_MINUTES,
    prepare_improvement_payload
)


HISTORY_VERSION = "1.0"

MAX_SNAPSHOT_BYTES = 1_000_000


# Validate database identifier
def valid_identifier(value):

    return type(value) is int and value > 0


# Retrieve a current improvement plan
def prepare_saved_improvement(session, report):

    stored = session.get("improvement_plan")

    if not stored or report["evaluated"] == 0:
        return None

    for daily_minutes in STUDY_MINUTES:

        payload = prepare_improvement_payload(

            report,

            daily_minutes
        )

        fingerprint = hashlib.sha256(

            json.dumps(

                payload,

                sort_keys=True,

                ensure_ascii=False

            ).encode("utf-8")

        ).hexdigest()

        if fingerprint == stored.get("fingerprint"):

            return {

                "daily_minutes": daily_minutes,

                "data": deepcopy(
                    stored["response"]["data"]
                )
            }

    return None


# Prepare interview snapshot for storage
def prepare_interview_record(session):

    if session.get("status") not in {

        "completed",

        "abandoned"
    }:

        raise ValueError(
            "Finish the interview before saving it."
        )

    session_id = session.get("session_id")

    if (
        not isinstance(session_id, str)
        or not re.fullmatch(r"[a-f0-9]{32}", session_id)
    ):

        raise ValueError(
            "Invalid interview session identifier."
        )

    if not session.get("questions"):

        raise ValueError(
            "No interview questions are available."
        )

    if session.get("completed_at") is None:

        raise ValueError(
            "Interview completion information is missing."
        )

    report = build_interview_performance(
        session
    )

    statistics = get_interview_statistics(
        session
    )

    completed_at = datetime.fromtimestamp(

        session["completed_at"],

        tz=timezone.utc

    ).replace(tzinfo=None)

    snapshot = {

        "version": HISTORY_VERSION,

        "configuration": deepcopy(
            session["configuration"]
        ),

        "questions": deepcopy(
            session["questions"]
        ),

        "answers": deepcopy(
            session["answers"]
        ),

        "performance": report,

        "improvement_plan": prepare_saved_improvement(
            session,
            report
        )
    }

    encoded = json.dumps(

        snapshot,

        ensure_ascii=False,

        allow_nan=False

    ).encode("utf-8")

    if len(encoded) > MAX_SNAPSHOT_BYTES:

        raise ValueError(
            "Interview report exceeds the storage limit."
        )

    return {

        "session_id": session_id,

        "target_role": report["target_role"],

        "interview_type": report["interview_type"],

        "difficulty": report["difficulty"],

        "status": report["status"],

        "question_count": report["total_questions"],

        "answered_count": report["answered"],

        "skipped_count": report["skipped"],

        "evaluated_count": report["evaluated"],

        "average_score": report["average_score"],

        "evaluation_coverage": (
            report["evaluation_coverage"]
        ),

        "duration_seconds": (
            statistics["duration_seconds"]
        ),

        "completed_at": completed_at,

        "snapshot": snapshot
    }


# Save a completed interview
def save_interview(
    user_id,
    session,
    consent=False
):

    if not valid_identifier(user_id):

        return {
            "success": False,
            "message": "Authentication required."
        }

    if consent is not True:

        return {

            "success": False,

            "message": (
                "Permission is required to save "
                "interview information."
            )
        }

    try:

        record = prepare_interview_record(
            session
        )

        history_id = save_interview_session(

            user_id,

            record
        )

        return {

            "success": True,

            "history_id": history_id,

            "message": (
                "Interview saved to your history."
            )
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
                "Unable to save interview history."
            )
        }


# Retrieve interview history
def fetch_interview_history(user_id):

    if not valid_identifier(user_id):

        return {

            "success": False,

            "records": [],

            "message": "Authentication required."
        }

    try:

        return {

            "success": True,

            "records": get_interview_history(
                user_id
            )
        }

    except Exception:

        return {

            "success": False,

            "records": [],

            "message": (
                "Unable to load interview history."
            )
        }


# Retrieve one saved interview
def fetch_saved_interview(user_id, history_id):

    if (
        not valid_identifier(user_id)
        or not valid_identifier(history_id)
    ):

        return {

            "success": False,

            "message": "Invalid interview request."
        }

    try:

        record = get_saved_interview(

            user_id,

            history_id
        )

        if record is None:

            return {

                "success": False,

                "message": "Interview not found."
            }

        return {

            "success": True,

            "record": record
        }

    except Exception:

        return {

            "success": False,

            "message": (
                "Unable to retrieve interview."
            )
        }


# Delete a saved interview
def remove_interview(
    user_id,
    history_id
):

    if (
        not valid_identifier(user_id)
        or not valid_identifier(history_id)
    ):

        return {

            "success": False,

            "message": "Invalid interview request."
        }

    try:

        deleted = delete_interview_session(

            user_id,

            history_id
        )

        if not deleted:

            return {

                "success": False,

                "message": "Interview not found."
            }

        return {

            "success": True,

            "message": (
                "Interview deleted successfully."
            )
        }

    except Exception:

        return {

            "success": False,

            "message": (
                "Unable to delete interview."
            )
        }