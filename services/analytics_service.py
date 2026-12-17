import logging

from database.analytics_repository import (
    get_analytics_data
)


LOGGER = logging.getLogger(__name__)

ANALYTICS_VERSION = "1.0"


COUNT_FIELDS = (

    "resume_count",

    "job_match_count",

    "ai_result_count",

    "career_report_count",

    "interview_count",

    "completed_interviews",

    "fully_evaluated_interviews",

    "evaluated_answers"
)


# Validate authenticated user
def valid_user_id(user_id):

    return type(user_id) is int and user_id > 0


# Generate recommended career action
def generate_next_action(counts):

    if counts["resume_count"] == 0:

        return {

            "title": "Start with your resume",

            "description": (
                "Analyze and save your resume to "
                "establish your professional profile."
            ),

            "button": "Analyze resume",

            "page": "resume_analyzer"
        }

    if counts["job_match_count"] == 0:

        return {

            "title": "Explore your job compatibility",

            "description": (
                "Compare your resume against a "
                "target job description."
            ),

            "button": "Open Job Matcher",

            "page": "job_matcher"
        }

    if counts["career_report_count"] == 0:

        return {

            "title": "Build your career strategy",

            "description": (
                "Identify development opportunities "
                "and create a learning roadmap."
            ),

            "button": "Explore career gaps",

            "page": "career_gap"
        }

    if counts["interview_count"] == 0:

        return {

            "title": "Prepare for your next interview",

            "description": (
                "Practice personalized interview "
                "questions and receive AI feedback."
            ),

            "button": "Start mock interview",

            "page": "mock_interview"
        }

    if counts["fully_evaluated_interviews"] == 0:

        return {

            "title": "Complete your interview evaluation",

            "description": (
                "Finish and fully evaluate a practice "
                "interview to establish a performance baseline."
            ),

            "button": "Practice interview",

            "page": "mock_interview"
        }

    return {

        "title": "Review your career progress",

        "description": (
            "Revisit your saved reports and continue "
            "developing your skills through practice."
        ),

        "button": "View your history",

        "page": "profile"
    }


# Build normalized dashboard analytics
def build_analytics_summary(data):

    raw_counts = data["counts"]

    counts = {

        field: int(raw_counts[field])

        for field in COUNT_FIELDS
    }

    latest_resume = data.get("latest_resume")

    if latest_resume is not None:

        latest_resume = {

            "analysis_id": latest_resume["analysis_id"],

            "file_name": latest_resume["file_name"],

            "total_skills": int(
                latest_resume["total_skills"] or 0
            ),

            "profile_coverage": (

                float(latest_resume["profile_coverage"])

                if latest_resume["profile_coverage"]
                is not None

                else None
            )
        }

    evaluated_percentage = (

        round(

            counts["fully_evaluated_interviews"]
            / counts["interview_count"] * 100,

            1
        )

        if counts["interview_count"] else 0
    )

    total_saved_activity = sum([

        counts["resume_count"],

        counts["job_match_count"],

        counts["ai_result_count"],

        counts["career_report_count"],

        counts["interview_count"]
    ])

    return {

        "version": ANALYTICS_VERSION,

        "counts": counts,

        "latest_resume": latest_resume,

        "total_saved_activity": total_saved_activity,

        "fully_evaluated_percentage": evaluated_percentage,

        "next_action": generate_next_action(counts)
    }


# Retrieve authenticated user analytics
def fetch_analytics(user_id):

    if not valid_user_id(user_id):

        return {

            "success": False,

            "message": "Authentication required."
        }

    try:

        data = get_analytics_data(
            user_id
        )

        analytics = build_analytics_summary(
            data
        )

        return {

            "success": True,

            "analytics": analytics
        }

    except Exception:

        LOGGER.exception(
            "Unable to retrieve dashboard analytics."
        )

        return {

            "success": False,

            "message": (
                "Unable to load career analytics."
            )
        }