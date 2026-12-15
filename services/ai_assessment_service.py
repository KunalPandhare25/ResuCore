from services.ai_service import (
    generate_ai_content
)

from services.ai_resume_service import (
    sanitize_professional_text,
    prepare_text_items
)

from utils.ai_prompts import build_ai_prompt

from utils.ai_response_validator import (
    validate_assessment_response
)

from utils.ai_config import AIConfig

ASSESSMENT_AI_VERSION = "1.0"

ASSESSMENT_TASKS = (
    "reality_check",
    "job_readiness"
)


# Prepare approved assessment information
def prepare_assessment_payload(result):

    if (
        not isinstance(result, dict)
        or not result.get("success")
    ):

        raise ValueError(
            "Completed assessment required."
        )

    task = result.get("assessment_type")

    if task not in ASSESSMENT_TASKS:

        raise ValueError(
            "Unsupported assessment type."
        )

    payload = {
        "assessment_type": task,

        "target_role": sanitize_professional_text(
            result.get("job_title", ""),
            150
        ),

        "preparation_score": result.get("score"),

        "preparation_rating": result["rating"],

        "evaluation_type": result["evaluation_type"],

        "assessment_dimensions": result["dimensions"],

        "recognized_skills": prepare_text_items(
            result.get("matched_skills", []),
            max_items=60
        ),

        "potential_skill_gaps": prepare_text_items(
            result.get("missing_skills", []),
            max_items=40
        ),

        "assessment_limitations": (
            result["disclaimer"]
        )
    }

    if task == "reality_check":

        payload["career_goal"] = result["goal"]

        payload["learning_budget"] = result["timeline"]

        payload["observations"] = result["observations"]

    else:

        payload["preparation_priorities"] = (
            result["priorities"]
        )

    return payload


# Generate personalized assessment guidance
def generate_assessment_guidance(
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

        task = payload["assessment_type"]

        if task not in ASSESSMENT_TASKS:

            raise ValueError(
                "Unsupported assessment task."
            )

        prompt = build_ai_prompt(
            task,
            payload
        )

    except (ValueError, KeyError, TypeError):

        return {
            "success": False,
            "message": "Invalid assessment request."
        }

    if len(prompt) > AIConfig.MAX_INPUT_CHARACTERS:

        return {
            "success": False,
            "message": "Assessment information is too long."
        }

    response = generate_ai_content(
        prompt=prompt,
        consent=consent,
        task=task
    )

    if not response["success"]:
        return response

    try:

        data = validate_assessment_response(
            response["content"]
        )

    except ValueError:

        return {
            "success": False,
            "error_type": "invalid_ai_response",
            "message": (
                "Gemini returned invalid assessment "
                "guidance. Please try again."
            ),
            "usage": response.get("usage", {})
        }

    return {
        "success": True,
        "version": ASSESSMENT_AI_VERSION,
        "task": task,
        "provider": response["provider"],
        "model": response["model"],
        "usage": response.get("usage", {}),
        "data": data,
        "message": (
            "Your personalized improvement "
            "strategy is ready."
        ),
        "disclaimer": (
            "AI guidance is intended to support "
            "career preparation decisions. "
            "Review its accuracy and suitability "
            "before following its recommendations."
        )
    }