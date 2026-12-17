import logging

from services.analytics_service import fetch_analytics

from database.career_insights_repository import (
    get_career_insight_data
)


LOGGER = logging.getLogger(__name__)

ACTION_VERSION = "1.0"


ACTION_ROUTES = {

    "resume": "resume_analyzer",

    "job_match": "job_matcher",

    "career": "career_gap",

    "interview": "mock_interview",

    "review_history": "profile"
}


# Build preparation milestones
def build_career_milestones(counts):

    return [

        {

            "id": "resume",

            "title": "Resume preparation",

            "recorded": (
                counts["resume_count"] > 0
            )
        },

        {

            "id": "job_match",

            "title": "Job exploration",

            "recorded": (
                counts["job_match_count"] > 0
            )
        },

        {

            "id": "career",

            "title": "Career development",

            "recorded": (
                counts["career_report_count"] > 0
            )
        },

        {

            "id": "interview",

            "title": "Interview preparation",

            "recorded": (
                counts["fully_evaluated_interviews"] > 0
            )
        }
    ]


# Build a recommended action
def create_action(
    action_id,
    title,
    description,
    button
):

    return {

        "action_id": action_id,

        "title": title,

        "description": description,

        "button": button,

        "page": ACTION_ROUTES[action_id]
    }


# Generate rule-based career actions
def generate_career_actions(counts):

    actions = []

    if counts["resume_count"] == 0:

        actions.append(

            create_action(

                "resume",

                "Establish your professional profile",

                "Analyze and save your resume to "
                "understand your available skills "
                "and professional information.",

                "Analyze resume"
            )
        )

    if counts["job_match_count"] == 0:

        actions.append(

            create_action(

                "job_match",

                "Explore job compatibility",

                "Compare your resume with a target "
                "job description to identify relevant "
                "skills and development opportunities.",

                "Open Job Matcher"
            )
        )

    if counts["career_report_count"] == 0:

        actions.append(

            create_action(

                "career",

                "Create a career development strategy",

                "Identify potential learning needs "
                "and organize your preparation.",

                "Explore career development"
            )
        )

    if counts["fully_evaluated_interviews"] == 0:

        actions.append(

            create_action(

                "interview",

                "Establish your interview baseline",

                "Complete an interview and evaluate "
                "every answer to establish comparable "
                "practice performance.",

                "Practice interview"
            )
        )

    if not actions:

        actions = [

            create_action(

                "review_history",

                "Review your progress",

                "Revisit previous analyses, career "
                "reports and interview feedback.",

                "View history"
            ),

            create_action(

                "interview",

                "Continue interview practice",

                "Complete another comparable interview "
                "to measure changes in your performance.",

                "Start mock interview"
            ),

            create_action(

                "job_match",

                "Explore another opportunity",

                "Compare your professional profile "
                "against another relevant job.",

                "Compare another job"
            )
        ]

    return actions


# Normalize database score
def normalize_score(value):

    if value is None:
        return None

    return float(value)


# Prepare limited career insight context
def prepare_career_context(
    analytics,
    details
):

    resume = analytics.get(
        "latest_resume"
    )

    job = details.get(
        "latest_job_match"
    )

    career = details.get(
        "latest_career_report"
    )

    interview = details.get(
        "latest_interview"
    )

    resume_summary = None

    job_summary = None

    career_summary = None

    interview_summary = None

    if resume:

        resume_summary = {

            "skills_identified": resume["total_skills"],

            "profile_coverage": normalize_score(
                resume["profile_coverage"]
            )
        }

    if job:

        job_summary = {

            "job_title": job["job_title"],

            "compatibility_score": normalize_score(
                job["compatibility_score"]
            ),

            "evaluation_type": job["evaluation_type"]
        }

    if career:

        career_summary = {

            "report_type": career["report_type"],

            "target_role": career["target_role"],

            "evaluation_type": career["evaluation_type"]
        }

    if interview:

        interview_summary = {

            "target_role": interview["target_role"],

            "interview_type": interview["interview_type"],

            "difficulty": interview["difficulty"],

            "status": interview["status"],

            "question_count": interview["question_count"],

            "evaluated_count": interview["evaluated_count"],

            "average_evaluated_score": normalize_score(
                interview["average_score"]
            )
        }

    return {

        "activity_counts": dict(
            analytics["counts"]
        ),

        "latest_resume": resume_summary,

        "latest_job_match": job_summary,

        "latest_career_report": career_summary,

        "latest_interview": interview_summary
    }


# Build complete action center
def build_action_center(
    analytics,
    details
):

    counts = analytics["counts"]

    milestones = build_career_milestones(
        counts
    )

    recorded = sum(

        item["recorded"]

        for item in milestones
    )

    return {

        "version": ACTION_VERSION,

        "milestones": milestones,

        "recorded_milestones": recorded,

        "total_milestones": len(milestones),

        "milestone_progress": round(

            recorded / len(milestones) * 100,

            1
        ),

        "actions": generate_career_actions(
            counts
        ),

        "context": prepare_career_context(

            analytics,

            details
        )
    }


# Retrieve authenticated career action center
def fetch_action_center(user_id):

    if (
        type(user_id) is not int
        or user_id <= 0
    ):

        return {

            "success": False,

            "message": "Authentication required."
        }

    try:

        response = fetch_analytics(
            user_id
        )

        if not response["success"]:
            return response

        details = get_career_insight_data(
            user_id
        )

        center = build_action_center(

            response["analytics"],

            details
        )

        return {

            "success": True,

            "data": center
        }

    except Exception:

        LOGGER.exception(
            "Unable to retrieve career action center."
        )

        return {

            "success": False,

            "message": (
                "Unable to load career recommendations."
            )
        }