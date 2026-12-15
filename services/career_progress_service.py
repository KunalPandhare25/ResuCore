from database.career_repository import (
    get_roadmap_progress,
    update_roadmap_week
)

from services.career_history_service import (
    fetch_career_report,
    valid_report_id,
    validate_saved_roadmap
)

from services.ai_usage_service import valid_user_id


# Calculate roadmap completion statistics
def calculate_roadmap_progress(
    weekly_plan,
    progress_records
):

    completed_weeks = {

        record["week_number"]

        for record in progress_records

        if record.get("completed")
    }

    milestones = []

    total_hours = 0

    completed_hours = 0

    completed_count = 0

    for item in weekly_plan:

        week = item["week"]

        hours = item["hours"]

        completed = week in completed_weeks

        total_hours += hours

        if completed:

            completed_count += 1

            completed_hours += hours

        milestones.append({
            **item,
            "completed": completed
        })

    total_weeks = len(weekly_plan)

    percentage = (

        round(
            completed_count / total_weeks * 100,
            2
        )

        if total_weeks

        else 0
    )

    next_milestone = next(
        (
            item
            for item in milestones
            if not item["completed"]
        ),
        None
    )

    return {

        "total_weeks": total_weeks,

        "completed_weeks": completed_count,

        "remaining_weeks": (
            total_weeks - completed_count
        ),

        "percentage": percentage,

        "total_planned_hours": total_hours,

        "completed_planned_hours": completed_hours,

        "remaining_planned_hours": (
            total_hours - completed_hours
        ),

        "next_milestone": next_milestone,

        "milestones": milestones,

        "fully_completed": (
            total_weeks > 0
            and completed_count == total_weeks
        )
    }


# Fetch progress for an owned roadmap
def fetch_roadmap_progress(
    user_id,
    report_id
):

    response = fetch_career_report(
        user_id,
        report_id
    )

    if not response["success"]:

        return response

    record = response["record"]

    if record["report_type"] != "learning_roadmap":

        return {
            "success": False,
            "message": "Selected report is not a learning roadmap."
        }

    try:

        report = record["report_json"]

        validate_saved_roadmap(report)

        plan = report["data"]["weekly_plan"]

        progress_records = get_roadmap_progress(
            user_id,
            report_id
        )

        progress = calculate_roadmap_progress(
            plan,
            progress_records
        )

        return {
            "success": True,
            "progress": progress
        }

    except Exception:

        return {
            "success": False,
            "message": "Unable to load roadmap progress."
        }


# Set weekly milestone completion
def set_week_completion(
    user_id,
    report_id,
    week_number,
    completed
):

    if (
        not valid_user_id(user_id)
        or not valid_report_id(report_id)
        or type(week_number) is not int
        or not 1 <= week_number <= 12
        or type(completed) is not bool
    ):

        return {
            "success": False,
            "message": "Invalid progress update."
        }

    try:

        updated = update_roadmap_week(
            user_id,
            report_id,
            week_number,
            completed
        )

        return {
            "success": updated,

            "message": (
                "Learning progress updated successfully."
                if updated
                else "Roadmap milestone not found."
            )
        }

    except Exception:

        return {
            "success": False,
            "message": "Unable to update learning progress."
        }