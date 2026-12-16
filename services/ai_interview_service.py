from services.ai_service import (
    generate_ai_content
)

from services.interview_service import (
    validate_interview_configuration,
    INTERVIEW_CATEGORY_MAP
)

from utils.ai_prompts import (
    build_ai_prompt
)

from utils.ai_response_validator import (
    validate_interview_questions_response
)

from utils.ai_config import AIConfig


INTERVIEW_AI_VERSION = "1.0"


# Generate personalized interview questions
def generate_interview_questions(
    payload,
    consent=False
):

    if consent is not True:

        return {
            "success": False,
            "error_type": "consent_required",
            "message": (
                "Permission is required before "
                "generating interview questions."
            )
        }

    try:

        if not isinstance(payload, dict):

            raise ValueError(
                "Invalid interview payload."
            )

        configuration = payload[
            "interview_configuration"
        ]

        validated_configuration = (
            validate_interview_configuration(

                target_role=configuration["target_role"],

                interview_type=configuration["interview_type"],

                difficulty=configuration["difficulty"],

                question_count=configuration["question_count"]
            )
        )

        expected_categories = list(
            INTERVIEW_CATEGORY_MAP[
                validated_configuration["interview_type"]
            ]
        )

        if payload.get(
            "allowed_question_categories"
        ) != expected_categories:

            raise ValueError(
                "Invalid interview categories."
            )

        if not isinstance(
            payload.get("candidate_context"),
            dict
        ):

            raise ValueError(
                "Invalid candidate context."
            )

        prompt = build_ai_prompt(
            "interview_questions",
            payload
        )

    except (ValueError, KeyError, TypeError):

        return {
            "success": False,
            "message": (
                "Unable to prepare the "
                "interview configuration."
            )
        }

    if len(prompt) > AIConfig.MAX_INPUT_CHARACTERS:

        return {
            "success": False,
            "message": (
                "Interview context exceeds the "
                "allowed input size."
            )
        }

    response = generate_ai_content(

        prompt=prompt,

        consent=consent,

        task="interview_questions"
    )

    if not response["success"]:

        return response

    try:

        data = validate_interview_questions_response(

            content=response["content"],

            expected_count=configuration["question_count"],

            expected_difficulty=configuration["difficulty"],

            allowed_categories=expected_categories
        )

    except ValueError:

        return {
            "success": False,

            "error_type": "invalid_ai_response",

            "message": (
                "Gemini returned an incomplete or "
                "invalid interview. Try generating "
                "the interview again."
            ),

            "usage": response.get("usage", {})
        }

    return {

        "success": True,

        "version": INTERVIEW_AI_VERSION,

        "task": "interview_questions",

        "provider": response["provider"],

        "model": response["model"],

        "usage": response.get("usage", {}),

        "configuration": validated_configuration,

        "data": data,

        "message": (
            "Your personalized interview "
            "questions are ready."
        ),

        "disclaimer": (
            "Generated interview questions are "
            "practice material. They do not represent "
            "confirmed employer interview questions "
            "or guarantee employment success."
        )
    }