import json
import math
import logging

from database.career_repository import (
    insert_career_report,
    get_career_reports,
    get_career_report,
    delete_career_report,
    get_career_statistics,
    get_career_score_history
)

from services.ai_usage_service import valid_user_id


LOGGER = logging.getLogger(__name__)

MAX_REPORT_SIZE = 250_000

REPORT_LABELS = {
    "career_gap": "Career Gap Analysis",
    "learning_roadmap": "Learning Roadmap",
    "career_paths": "Career Path Analysis",
    "career_recommendations": "AI Career Recommendations",
    "reality_check": "Career Reality Check",
    "job_readiness": "Job Readiness",
    "reality_guidance": "Reality Check Guidance",
    "readiness_guidance": "Job Readiness Guidance"
}

AI_REPORT_TASKS = {
    "learning_roadmap": "learning_roadmap",
    "career_recommendations": "career_recommendations",
    "reality_guidance": "reality_check",
    "readiness_guidance": "job_readiness"
}


# Validate report identifier
def valid_report_id(value):

    return (
        type(value) is int
        and value > 0
    )


# Normalize nullable report score
def normalize_report_score(value):

    if value is None:

        return None

    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or not 0 <= value <= 100
    ):

        raise ValueError("Invalid report score.")

    return round(value, 2)


# Validate roadmap structure
def validate_saved_roadmap(result):

    data = result.get("data")

    if not isinstance(data, dict):

        raise ValueError("Invalid roadmap data.")

    plan = data.get("weekly_plan")

    if (
        not isinstance(plan, list)
        or len(plan) not in (4, 8, 12)
    ):

        raise ValueError("Invalid weekly roadmap.")

    for index, item in enumerate(plan, start=1):

        if not isinstance(item, dict):

            raise ValueError("Invalid roadmap entry.")

        if (
            type(item.get("week")) is not int
            or item["week"] != index
        ):

            raise ValueError("Invalid roadmap week.")

        hours = item.get("hours")

        if type(hours) is not int or not 1 <= hours <= 30:

            raise ValueError("Invalid roadmap hours.")

        for field in [
            "focus",
            "practical_task",
            "checkpoint"
        ]:

            if (
                not isinstance(item.get(field), str)
                or not item[field].strip()
            ):

                raise ValueError(
                    f"Missing roadmap field: {field}"
                )

        topics = item.get("topics")

        if (
            not isinstance(topics, list)
            or any(
                not isinstance(topic, str)
                for topic in topics
            )
        ):

            raise ValueError("Invalid roadmap topics.")


# Prepare a career report for storage
def prepare_career_report(
    report_type,
    result,
    title
):

    if report_type not in REPORT_LABELS:

        raise ValueError("Unsupported career report type.")

    if (
        not isinstance(result, dict)
        or result.get("success") is not True
    ):

        raise ValueError("Completed career report required.")

    if not isinstance(title, str):

        raise ValueError("Invalid report title.")

    title = title.strip()

    if not title or len(title) > 150:

        raise ValueError("Enter a valid report title.")

    expected_task = AI_REPORT_TASKS.get(report_type)

    if expected_task:

        if result.get("task") != expected_task:

            raise ValueError("Incorrect AI report type.")

        if not isinstance(result.get("data"), dict):

            raise ValueError("Invalid AI report data.")

    if report_type == "learning_roadmap":

        validate_saved_roadmap(result)

    if report_type == "career_gap":

        if not isinstance(result.get("metrics"), dict):

            raise ValueError("Career gap metrics required.")

    if report_type == "career_paths":

        if not isinstance(result.get("recommendations"), list):

            raise ValueError("Career recommendations required.")

    if report_type in (
        "reality_check",
        "job_readiness"
    ):

        if result.get("assessment_type") != report_type:

            raise ValueError("Incorrect assessment type.")

        if not isinstance(result.get("dimensions"), dict):

            raise ValueError("Assessment dimensions required.")

    score = None

    if report_type == "career_gap":

        score = result["metrics"].get("coverage")

    elif report_type in (
        "reality_check",
        "job_readiness"
    ):

        score = result.get("score")

    score = normalize_report_score(score)

    preferences = result.get("preferences") or {}

    target_role = (
        result.get("job_title")
        or preferences.get("target_role")
        or result.get("target_role")
        or ""
    )

    if not isinstance(target_role, str):

        target_role = ""

    # Exclude internal request information
    excluded_fields = {
        "prompt",
        "raw_prompt",
        "raw_text",
        "extracted_text",
        "original_content",
        "request_id",
        "usage_warning",
        "usage_recorded"
    }

    report = {
        key: value
        for key, value in result.items()
        if key not in excluded_fields
    }

    encoded = json.dumps(
        report,
        ensure_ascii=False,
        allow_nan=False
    )

    if len(encoded.encode("utf-8")) > MAX_REPORT_SIZE:

        raise ValueError("Career report is too large.")

    return {
        "report_type": report_type,
        "title": title,
        "target_role": target_role[:150] or None,
        "score": score,
        "evaluation_type": result.get("evaluation_type"),
        "report": report
    }


# Save a validated career report
def save_career_report(
    user_id,
    report_type,
    result,
    title
):

    if not valid_user_id(user_id):

        return {
            "success": False,
            "message": "Authentication required."
        }

    try:

        prepared = prepare_career_report(
            report_type,
            result,
            title
        )

        report_id = insert_career_report(
            user_id=user_id,
            **prepared
        )

        return {
            "success": True,
            "report_id": report_id,
            "message": "Career report saved successfully."
        }

    except (ValueError, TypeError) as error:

        return {
            "success": False,
            "message": str(error)
        }

    except Exception as error:

        LOGGER.warning(
            "Career report save failed: %s",
            type(error).__name__
        )

        return {
            "success": False,
            "message": "Unable to save career report."
        }


# Fetch career report history
def fetch_career_history(user_id):

    if not valid_user_id(user_id):

        return {
            "success": False,
            "message": "Authentication required."
        }

    try:

        return {
            "success": True,
            "records": get_career_reports(user_id)
        }

    except Exception:

        return {
            "success": False,
            "message": "Unable to load career history."
        }


# Fetch one career report
def fetch_career_report(
    user_id,
    report_id
):

    if (
        not valid_user_id(user_id)
        or not valid_report_id(report_id)
    ):

        return {
            "success": False,
            "message": "Invalid career report request."
        }

    try:

        record = get_career_report(
            user_id,
            report_id
        )

        if record is None:

            return {
                "success": False,
                "message": "Career report not found."
            }

        return {
            "success": True,
            "record": record
        }

    except Exception:

        return {
            "success": False,
            "message": "Unable to retrieve career report."
        }


# Remove a saved career report
def remove_career_report(
    user_id,
    report_id
):

    if (
        not valid_user_id(user_id)
        or not valid_report_id(report_id)
    ):

        return {
            "success": False,
            "message": "Invalid career report request."
        }

    try:

        deleted = delete_career_report(
            user_id,
            report_id
        )

        return {
            "success": deleted,
            "message": (
                "Career report deleted successfully."
                if deleted
                else "Career report not found."
            )
        }

    except Exception:

        return {
            "success": False,
            "message": "Unable to delete career report."
        }


# Fetch career dashboard statistics
def fetch_career_statistics(user_id):

    if not valid_user_id(user_id):

        return {
            "success": False,
            "message": "Authentication required."
        }

    try:

        return {
            "success": True,
            "statistics": get_career_statistics(user_id)
        }

    except Exception:

        return {
            "success": False,
            "message": "Unable to load career statistics."
        }


# Fetch assessment score history
def fetch_career_score_history(user_id):

    if not valid_user_id(user_id):

        return {
            "success": False,
            "message": "Authentication required."
        }

    try:

        return {
            "success": True,
            "records": get_career_score_history(user_id)
        }

    except Exception:

        return {
            "success": False,
            "message": "Unable to load assessment history."
        }