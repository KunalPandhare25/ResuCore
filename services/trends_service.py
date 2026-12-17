import logging

from datetime import (
    datetime,
    timedelta,
    timezone
)

from database.trends_repository import (
    ACTIVITY_SOURCES,
    get_trend_data
)

from services.interview_progress_service import (
    get_interview_group
)


LOGGER = logging.getLogger(__name__)

TREND_PERIODS = (7, 30, 90)

TREND_VERSION = "1.0"


# Calculate selected date range
def calculate_date_range(days, today=None):

    if (
        type(days) is not int
        or days not in TREND_PERIODS
    ):

        raise ValueError(
            "Invalid analytics time period."
        )

    if today is None:

        today = datetime.now(
            timezone.utc
        ).date()

    start_date = today - timedelta(
        days=days - 1
    )

    end_date = today + timedelta(
        days=1
    )

    return start_date, end_date


# Build continuous daily activity
def build_activity_series(
    activity,
    start_date,
    end_date
):

    totals = {}

    current_date = start_date

    while current_date < end_date:

        totals[current_date] = {

            label: 0

            for label in ACTIVITY_SOURCES
        }

        current_date += timedelta(
            days=1
        )

    for record in activity:

        activity_date = record[
            "activity_date"
        ]

        activity_type = record[
            "activity_type"
        ]

        if (
            activity_date in totals

            and activity_type in ACTIVITY_SOURCES
        ):

            totals[activity_date][activity_type] += (
                int(record["total"])
            )

    series = []

    for activity_date, values in totals.items():

        for activity_type, total in values.items():

            series.append({

                "date": activity_date.isoformat(),

                "activity_type": activity_type,

                "total": total
            })

    return series


# Summarize module activity
def build_activity_distribution(series):

    totals = {

        label: 0

        for label in ACTIVITY_SOURCES
    }

    active_dates = set()

    for record in series:

        total = record["total"]

        totals[record["activity_type"]] += total

        if total > 0:

            active_dates.add(
                record["date"]
            )

    total_activity = sum(
        totals.values()
    )

    distribution = [

        {

            "activity_type": label,

            "total": total,

            "percentage": (

                round(
                    total / total_activity * 100,
                    1
                )

                if total_activity

                else 0
            )
        }

        for label, total in totals.items()
    ]

    distribution.sort(

        key=lambda item: item["total"],

        reverse=True
    )

    return {

        "distribution": distribution,

        "total_activity": total_activity,

        "active_days": len(active_dates)
    }


# Group comparable interviews
def group_interview_trends(records):

    groups = {}

    for record in records:

        key = get_interview_group(
            record
        )

        if key not in groups:

            groups[key] = {

                "label": (

                    f'{record["target_role"]} · '

                    f'{record["interview_type"]} · '

                    f'{record["difficulty"]} · '

                    f'{record["question_count"]} questions'
                ),

                "records": []
            }

        groups[key]["records"].append(
            record
        )

    return list(groups.values())


# Build analytics trend report
def build_trend_report(
    data,
    start_date,
    end_date
):

    series = build_activity_series(

        data["activity"],

        start_date,

        end_date
    )

    summary = build_activity_distribution(
        series
    )

    groups = group_interview_trends(
        data["interviews"]
    )

    return {

        "version": TREND_VERSION,

        "start_date": start_date.isoformat(),

        "end_date": (

            end_date - timedelta(days=1)

        ).isoformat(),

        "activity_series": series,

        "total_activity": summary["total_activity"],

        "active_days": summary["active_days"],

        "distribution": summary["distribution"],

        "interview_groups": groups
    }


# Retrieve user-specific career trends
def fetch_career_trends(
    user_id,
    days=30
):

    if (
        type(user_id) is not int
        or user_id <= 0
    ):

        return {

            "success": False,

            "message": "Authentication required."
        }

    try:

        start_date, end_date = (
            calculate_date_range(days)
        )

        data = get_trend_data(

            user_id,

            start_date,

            end_date
        )

        report = build_trend_report(

            data,

            start_date,

            end_date
        )

        return {

            "success": True,

            "report": report
        }

    except ValueError as error:

        return {

            "success": False,

            "message": str(error)
        }

    except Exception:

        LOGGER.exception(
            "Unable to retrieve career trends."
        )

        return {

            "success": False,

            "message": (
                "Unable to load career progress trends."
            )
        }