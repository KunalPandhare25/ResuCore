from services.ai_resume_service import (
    sanitize_professional_text,
    prepare_text_items,
    prepare_resume_context
)

INTERVIEW_VERSION = "1.0"

INTERVIEW_TYPES = (
    "Technical",
    "HR",
    "Behavioral",
    "Project-based",
    "Mixed"
)

INTERVIEW_DIFFICULTIES = (
    "Beginner",
    "Intermediate",
    "Advanced"
)

QUESTION_COUNTS = (
    5,
    10,
    15
)

CONTEXT_SOURCES = (
    "Manual setup",
    "Saved resume",
    "Saved job comparison"
)

QUESTION_CATEGORIES = (
    "technical",
    "hr",
    "behavioral",
    "project"
)

INTERVIEW_CATEGORY_MAP = {
    "Technical": ("technical",),
    "HR": ("hr",),
    "Behavioral": ("behavioral",),
    "Project-based": ("project",),
    "Mixed": QUESTION_CATEGORIES
}


# Validate interview configuration
def validate_interview_configuration(
    target_role,
    interview_type,
    difficulty,
    question_count
):

    if not isinstance(target_role, str):

        raise ValueError(
            "Invalid target role."
        )

    target_role = target_role.strip()

    if not 2 <= len(target_role) <= 150:

        raise ValueError(
            "Enter a valid target role."
        )

    if interview_type not in INTERVIEW_TYPES:

        raise ValueError(
            "Unsupported interview type."
        )

    if difficulty not in INTERVIEW_DIFFICULTIES:

        raise ValueError(
            "Unsupported interview difficulty."
        )

    if (
        type(question_count) is not int
        or question_count not in QUESTION_COUNTS
    ):

        raise ValueError(
            "Unsupported question count."
        )

    return {
        "target_role": target_role,
        "interview_type": interview_type,
        "difficulty": difficulty,
        "question_count": question_count
    }


# Prepare manual interview context
def prepare_manual_interview_context(
    skills=None,
    experience=""
):

    if skills is None:
        skills = []

    if not isinstance(skills, list):

        raise ValueError(
            "Invalid skills information."
        )

    if any(
        not isinstance(skill, str)
        for skill in skills
    ):

        raise ValueError(
            "Skills must contain text values."
        )

    if not isinstance(experience, str):

        raise ValueError(
            "Invalid experience information."
        )

    return {
        "source": "manual",
        "recognized_skills": prepare_text_items(
            skills,
            max_items=30,
            max_length=100
        ),
        "professional_background": (
            sanitize_professional_text(
                experience,
                1500
            )
        )
    }


# Prepare saved resume interview context
def prepare_resume_interview_context(
    analysis
):

    if (
        not isinstance(analysis, dict)
        or not analysis.get("success")
    ):

        raise ValueError(
            "Valid resume analysis required."
        )

    context = prepare_resume_context(
        analysis
    )

    return {
        "source": "resume",
        "candidate_profile": context
    }


# Prepare saved job interview context
def prepare_job_interview_context(
    match_result,
    resume_analysis=None
):

    if (
        not isinstance(match_result, dict)
        or not match_result.get("success")
    ):

        raise ValueError(
            "Valid job comparison required."
        )

    overall = match_result.get(
        "overall",
        {}
    )

    job_analysis = match_result.get(
        "job_analysis",
        {}
    )

    context = {
        "source": "job_match",

        "target_role": sanitize_professional_text(
            match_result.get("job_title", ""),
            150
        ),

        "recognized_matching_skills": (
            prepare_text_items(
                overall.get("matched_skills", []),
                max_items=40
            )
        ),

        "potential_skill_gaps": (
            prepare_text_items(
                overall.get("missing_skills", []),
                max_items=40
            )
        ),

        "job_requirements": (
            sanitize_professional_text(
                job_analysis.get("cleaned_text", ""),
                4000
            )
        )
    }

    if resume_analysis is not None:

        context["candidate_profile"] = (
            prepare_resume_context(
                resume_analysis
            )
        )

    return context


# Build complete interview request
def prepare_interview_payload(
    target_role,
    interview_type,
    difficulty,
    question_count,
    context
):

    configuration = validate_interview_configuration(
        target_role,
        interview_type,
        difficulty,
        question_count
    )

    if not isinstance(context, dict):

        raise ValueError(
            "Invalid interview context."
        )

    if context.get("source") not in (
        "manual",
        "resume",
        "job_match"
    ):

        raise ValueError(
            "Unsupported interview context."
        )

    configuration["target_role"] = (
        sanitize_professional_text(
            configuration["target_role"],
            150
        )
    )

    if not configuration["target_role"]:

        raise ValueError(
            "Valid target role required."
        )

    return {
        "interview_configuration": configuration,

        "allowed_question_categories": list(
            INTERVIEW_CATEGORY_MAP[interview_type]
        ),

        "candidate_context": context
    }