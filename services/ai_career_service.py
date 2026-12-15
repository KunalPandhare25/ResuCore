from services.ai_service import generate_ai_content

from services.ai_resume_service import prepare_text_items

from utils.ai_prompts import build_ai_prompt

from utils.ai_response_validator import (
    validate_career_recommendations_response
)

from utils.ai_config import AIConfig

AI_CAREER_VERSION = "1.0"


# Prepare career recommendation payload
def prepare_career_payload(result):

    if not isinstance(result, dict):

        raise ValueError(
            "Valid career prediction required."
        )

    if not result.get("success"):

        raise ValueError(
            "Completed career prediction required."
        )

    profile = result["profile"]

    recommendations = [
        item
        for item in result["recommendations"]
        if item["score"] is not None
    ][:3]

    if not recommendations:

        raise ValueError(
            "Insufficient career alignment information."
        )

    roles = []

    for item in recommendations:

        roles.append({
            "role_id": item["role_id"],
            "title": item["title"],
            "domain": item["domain"],
            "alignment_score": item["score"],
            "evaluation_type": item["evaluation_type"],
            "dimensions": item["dimensions"],

            "recognized_technical_skills": (
                item["technical"]["matched"]
            ),

            "potential_technical_gaps": (
                item["technical"]["missing"]
            ),

            "matched_interests": (
                item["interests"]["matched"]
            ),

            "matched_preferences": (
                item["preferences"]["matched"]
            ),

            "portfolio_idea": item["portfolio_idea"]
        })

    return {
        "recognized_technical_skills": prepare_text_items(
            profile["technical_skills"],
            max_items=60
        ),

        "recognized_professional_skills": prepare_text_items(
            profile["professional_skills"],
            max_items=20
        ),

        "career_interests": prepare_text_items(
            profile["interests"],
            max_items=12
        ),

        "work_preferences": prepare_text_items(
            profile["preferences"],
            max_items=9
        ),

        "ranked_career_roles": roles
    }


# Generate personalized career guidance
def generate_career_recommendations(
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

        roles = payload["ranked_career_roles"]

        if (
            not isinstance(roles, list)
            or not 1 <= len(roles) <= 3
        ):

            raise ValueError(
                "Invalid career role selection."
            )

        role_ids = [
            item["role_id"]
            for item in roles
        ]

        if len(set(role_ids)) != len(role_ids):

            raise ValueError(
                "Duplicate career roles."
            )

        prompt = build_ai_prompt(
            "career_recommendations",
            payload
        )

    except (ValueError, KeyError, TypeError):

        return {
            "success": False,
            "message": "Invalid career recommendation request."
        }

    if len(prompt) > AIConfig.MAX_INPUT_CHARACTERS:

        return {
            "success": False,
            "message": "Career recommendation input is too long."
        }

    response = generate_ai_content(
        prompt=prompt,
        consent=consent,
        task="career_recommendations"
    )

    if not response["success"]:
        return response

    try:

        data = validate_career_recommendations_response(
            response["content"],
            expected_role_ids=role_ids
        )

    except ValueError:

        return {
            "success": False,
            "error_type": "invalid_ai_response",
            "message": (
                "Gemini returned invalid career "
                "recommendations. Please try again."
            ),
            "usage": response.get("usage", {})
        }

    return {
        "success": True,
        "version": AI_CAREER_VERSION,
        "task": "career_recommendations",
        "provider": response["provider"],
        "model": response["model"],
        "usage": response.get("usage", {}),
        "data": data,
        "message": "Your personalized career guidance is ready.",
        "disclaimer": (
            "These recommendations are exploratory "
            "career guidance, not professional aptitude "
            "assessments or employment guarantees."
        )
    }