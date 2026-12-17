import csv
import json
import hashlib
import logging

from io import StringIO

from datetime import datetime, timezone

from services.career_action_service import (
    fetch_action_center
)

from services.trends_service import (
    TREND_PERIODS,
    fetch_career_trends
)

from services.interview_progress_service import (
    build_interview_progress
)

from services.ai_career_insights_service import (
    prepare_insights_payload,
    validate_career_insights
)


LOGGER = logging.getLogger(__name__)

EXPORT_VERSION = "1.0"


ACTIVITY_LABELS = {

    "resume_count": "Saved resume analyses",

    "job_match_count": "Saved job comparisons",

    "ai_result_count": "Saved AI results",

    "career_report_count": "Saved career reports",

    "interview_count": "Saved mock interviews"
}


# Convert interview dates to UTC strings
def format_export_date(value):

    if isinstance(value, datetime):

        if value.tzinfo is None:

            value = value.replace(
                tzinfo=timezone.utc
            )

        return value.astimezone(
            timezone.utc
        ).isoformat()

    return str(value)


# Retrieve current cached AI insights
def get_current_ai_insights(
    center,
    stored,
    target_role=""
):

    if not stored:
        return None

    try:

        payload = prepare_insights_payload(

            center,

            target_role
        )

        fingerprint = hashlib.sha256(

            json.dumps(

                payload,

                sort_keys=True,

                ensure_ascii=False,

                allow_nan=False

            ).encode("utf-8")

        ).hexdigest()

        if stored["fingerprint"] != fingerprint:

            return None

        result = validate_career_insights(

            stored["response"]["data"],

            payload["allowed_action_ids"]
        )

        return {

            "target_role": target_role,

            "data": result
        }

    except (
        ValueError,
        KeyError,
        TypeError
    ):

        return None


# Prepare interview progress groups
def prepare_interview_progress(groups):

    results = []

    for group in groups:

        records = group["records"]

        if not records:
            continue

        progress = build_interview_progress(

            records,

            records[0]
        )

        if not progress["attempts"]:
            continue

        attempts = [

            {

                "attempt_number": item["attempt_number"],

                "date": format_export_date(
                    item["date"]
                ),

                "score": item["score"]
            }

            for item in progress["attempts"]
        ]

        results.append({

            "configuration": group["label"],

            "total_attempts": progress["total_attempts"],

            "first_score": progress["first_score"],

            "latest_score": progress["latest_score"],

            "best_score": progress["best_score"],

            "overall_change": progress["overall_change"],

            "attempts": attempts
        })

    results.sort(

        key=lambda item: item["attempts"][-1]["date"],

        reverse=True
    )

    return results


# Build unified export report
def build_career_export(
    center,
    trends,
    ai_insights=None
):

    context = center["context"]

    counts = context["activity_counts"]

    return {

        "version": EXPORT_VERSION,

        "report_title": (
            "ResuCore Career Intelligence Report"
        ),

        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "reporting_period": {

            "start_date": trends["start_date"],

            "end_date": trends["end_date"],

            "timezone": "UTC"
        },

        "all_time_activity": {

            label: counts[field]

            for field, label in ACTIVITY_LABELS.items()
        },

        "latest_resume": context["latest_resume"],

        "latest_job_match": context["latest_job_match"],

        "latest_career_report": (
            context["latest_career_report"]
        ),

        "latest_interview": context["latest_interview"],

        "preparation_milestones": [

            {

                "title": item["title"],

                "recorded": item["recorded"]
            }

            for item in center["milestones"]
        ],

        "period_activity": {

            "total_activity": trends["total_activity"],

            "active_days": trends["active_days"],

            "distribution": trends["distribution"],

            "daily_activity": trends["activity_series"]
        },

        "interview_progress": prepare_interview_progress(
            trends["interview_groups"]
        ),

        "recommended_actions": [

            {

                "title": item["title"],

                "description": item["description"]
            }

            for item in center["actions"]
        ],

        "ai_insights": ai_insights,

        "limitations": [

            "Saved activity counts do not establish "
            "professional competence.",

            "Profile coverage is not an ATS score.",

            "Job compatibility scores are estimates, "
            "not hiring predictions.",

            "Interview scores reflect AI-evaluated "
            "written answers.",

            "Interview progress compares fully evaluated "
            "attempts with matching configurations."
        ]
    }


# Retrieve complete career report
def prepare_career_export(
    user_id,
    days=30,
    stored_insights=None,
    target_role=""
):

    if type(user_id) is not int or user_id <= 0:

        return {

            "success": False,

            "message": "Authentication required."
        }

    if type(days) is not int or days not in TREND_PERIODS:

        return {

            "success": False,

            "message": "Invalid reporting period."
        }

    try:

        action_response = fetch_action_center(
            user_id
        )

        if not action_response["success"]:

            return action_response

        trend_response = fetch_career_trends(

            user_id,

            days
        )

        if not trend_response["success"]:

            return trend_response

        center = action_response["data"]

        ai_insights = get_current_ai_insights(

            center,

            stored_insights,

            target_role
        )

        report = build_career_export(

            center,

            trend_response["report"],

            ai_insights
        )

        return {

            "success": True,

            "report": report,

            "ai_insights_included": (
                ai_insights is not None
            )
        }

    except Exception:

        LOGGER.exception(
            "Unable to prepare career report."
        )

        return {

            "success": False,

            "message": (
                "Unable to prepare career report."
            )
        }


# Generate JSON export
def export_career_json(report):

    return json.dumps(

        report,

        indent=2,

        ensure_ascii=False,

        allow_nan=False

    ).encode("utf-8")


# Protect spreadsheet cells from formula injection
def safe_csv_value(value):

    if isinstance(value, str):

        stripped = value.lstrip()

        if (

            stripped.startswith(("=", "+", "-", "@"))

            or value.startswith(("\t", "\r", "\n"))
        ):

            return "'" + value

    return value


# Generate CSV analytics export
def export_career_csv(report):

    buffer = StringIO()

    writer = csv.writer(buffer)

    writer.writerow([

        "section",

        "date",

        "metric",

        "value",

        "unit",

        "context"
    ])

    def add_row(values):

        writer.writerow([

            safe_csv_value(value)

            for value in values
        ])

    for label, count in report[
        "all_time_activity"
    ].items():

        add_row([

            "all_time_activity",

            "",

            label,

            count,

            "count",

            ""
        ])

    for item in report[
        "period_activity"
    ]["distribution"]:

        add_row([

            "activity_distribution",

            "",

            item["activity_type"],

            item["total"],

            "count",

            ""
        ])

    for item in report[
        "period_activity"
    ]["daily_activity"]:

        add_row([

            "daily_activity",

            item["date"],

            item["activity_type"],

            item["total"],

            "count",

            ""
        ])

    for group in report["interview_progress"]:

        for attempt in group["attempts"]:

            add_row([

                "interview_progress",

                attempt["date"],

                f'Attempt {attempt["attempt_number"]}',

                attempt["score"],

                "percentage",

                group["configuration"]
            ])

    return buffer.getvalue().encode(
        "utf-8-sig"
    )