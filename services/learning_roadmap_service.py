
from services.ai_service import generate_ai_content

from services.ai_resume_service import (
    sanitize_professional_text,
    prepare_text_items
)

from utils.ai_prompts import build_ai_prompt

from utils.ai_response_validator import (
    validate_roadmap_response
)

from utils.ai_config import AIConfig


ROADMAP_VERSION = "1.0"

ROADMAP_DURATIONS = (4, 8, 12)

LEARNING_APPROACHES = (
    "Project-based",
    "Theory and practice",
    "Interview-focused"
)


# Validate learning preferences
def validate_learning_preferences(
    weeks,
    weekly_hours,
    approach
):

    if (
        type(weeks) is not int
        or weeks not in ROADMAP_DURATIONS
    ):

        raise ValueError(
            "Invalid roadmap duration."
        )

    if (
        type(weekly_hours) is not int
        or not 2 <= weekly_hours <= 30
    ):

        raise ValueError(
            "Weekly study hours must be "
            "between 2 and 30."
        )

    if approach not in LEARNING_APPROACHES:

        raise ValueError(
            "Invalid learning approach."
        )


# Prepare approved learning context
def prepare_roadmap_payload(
    gap_result,
    selected_skills,
    weeks,
    weekly_hours,
    approach
):

    if not isinstance(gap_result, dict):

        raise ValueError(
            "Valid career gap analysis required."
        )

    if not gap_result.get("success"):

        raise ValueError(
            "Completed career gap analysis required."
        )

    validate_learning_preferences(
        weeks,
        weekly_hours,
        approach
    )

    if not isinstance(selected_skills, list):

        raise ValueError(
            "Invalid learning skill selection."
        )

    if any(
        not isinstance(skill, str)
        for skill in selected_skills
    ):

        raise ValueError(
            "Invalid selected skill."
        )

    selected = list(
        dict.fromkeys(selected_skills)
    )

    if not selected:

        raise ValueError(
            "Select at least one skill to learn."
        )

    if len(selected) > 10:

        raise ValueError(
            "Select a maximum of 10 skills."
        )

    allowed_skills = set(
        gap_result.get("missing_skills", [])
    )

    if not set(selected).issubset(allowed_skills):

        raise ValueError(
            "Selected skills must belong "
            "to the current gap analysis."
        )

    selected = prepare_text_items(
        selected,
        max_items=10
    )

    if not selected:

        raise ValueError(
            "No valid learning skills selected."
        )

    return {
        "target_role": sanitize_professional_text(
            gap_result.get("job_title", ""),
            150
        ),

        "recognized_current_skills": prepare_text_items(
            gap_result.get("matched_skills", []),
            max_items=60
        ),

        "confirmed_learning_needs": selected,

        "duration_weeks": weeks,

        "weekly_study_hours": weekly_hours,

        "total_available_hours": (
            weeks * weekly_hours
        ),

        "learning_approach": approach
    }


# Generate personalized learning roadmap
def generate_learning_roadmap(
    payload,
    consent=False
):

    if consent is not True:

        return {
            "success": False,
            "error_type": "consent_required",
            "message": "Permission is required."
        }

    try:

        validate_learning_preferences(
            payload["duration_weeks"],
            payload["weekly_study_hours"],
            payload["learning_approach"]
        )

        skills = payload["confirmed_learning_needs"]

        if (
            not isinstance(skills, list)
            or not 1 <= len(skills) <= 10
            or any(
                not isinstance(skill, str)
                or not skill.strip()
                for skill in skills
            )
        ):

            raise ValueError(
                "Invalid learning skills."
            )

        prompt = build_ai_prompt(
            "learning_roadmap",
            payload
        )

    except (ValueError, TypeError, KeyError):

        return {
            "success": False,
            "message": "Invalid learning roadmap request."
        }

    if len(prompt) > AIConfig.MAX_INPUT_CHARACTERS:

        return {
            "success": False,
            "message": "Learning request is too long."
        }

    response = generate_ai_content(
        prompt=prompt,
        consent=consent,
        task="learning_roadmap"
    )

    if not response["success"]:
        return response

    try:

        data = validate_roadmap_response(
            response["content"],
            expected_weeks=payload[
                "duration_weeks"
            ],
            weekly_hours=payload[
                "weekly_study_hours"
            ]
        )

    except ValueError:

        return {
            "success": False,
            "error_type": "invalid_ai_response",
            "message": (
                "Gemini returned an invalid "
                "learning roadmap. Please try again."
            ),
            "usage": response.get("usage", {})
        }

    return {
        "success": True,
        "version": ROADMAP_VERSION,
        "task": "learning_roadmap",
        "provider": response["provider"],
        "model": response["model"],
        "usage": response.get("usage", {}),
        "data": data,
        "preferences": {
            "target_role": payload["target_role"],
            "duration_weeks": payload[
                "duration_weeks"
            ],
            "weekly_study_hours": payload[
                "weekly_study_hours"
            ],
            "learning_approach": payload[
                "learning_approach"
            ]
        },
        "message": (
            "Your personalized learning "
            "roadmap is ready."
        ),
        "disclaimer": (
            "This is an AI-generated learning plan. "
            "Review its feasibility and adapt it "
            "to your actual progress. Completion "
            "does not guarantee mastery or employment."
        )
    }
