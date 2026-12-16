import json

from services.ai_service import generate_ai_content

from utils.ai_config import AIConfig

from utils.ai_prompts import build_ai_prompt


IMPROVEMENT_VERSION = "1.0"

STUDY_MINUTES = (15, 30, 45, 60)


# Prepare limited performance context
def prepare_improvement_payload(
    report,
    daily_minutes=30
):

    if report["evaluated"] < 1:

        raise ValueError(
            "Evaluate at least one answer first."
        )

    if (
        type(daily_minutes) is not int
        or daily_minutes not in STUDY_MINUTES
    ):

        raise ValueError(
            "Invalid daily study duration."
        )

    return {

        "target_role": report["target_role"],

        "interview_type": report["interview_type"],

        "difficulty": report["difficulty"],

        "average_score": report["average_score"],

        "total_questions": report["total_questions"],

        "evaluated_answers": report["evaluated"],

        "evaluation_coverage": report["evaluation_coverage"],

        "dimensions": report["dimensions"],

        "categories": report["categories"],

        "learning_priorities": (
            report["learning_priorities"]
        ),

        "local_recommendations": (
            report["recommendations"]
        ),

        "study_minutes_per_day": daily_minutes,

        "plan_days": 7
    }


# Validate a text field
def validate_plan_text(value):

    if (
        not isinstance(value, str)
        or not value.strip()
        or len(value) > 6000
    ):

        raise ValueError(
            "Invalid improvement plan content."
        )

    return value.strip()


# Validate the AI improvement response
def validate_improvement_response(content):

    if isinstance(content, str):

        try:

            content = json.loads(content)

        except json.JSONDecodeError:

            raise ValueError(
                "Invalid improvement response JSON."
            )

    if not isinstance(content, dict):

        raise ValueError(
            "Invalid improvement response."
        )

    result = {

        "overview": validate_plan_text(
            content.get("overview")
        )
    }

    list_fields = [

        "learning_priorities",

        "answering_strategies",

        "success_indicators",

        "review_notes"
    ]

    for field in list_fields:

        values = content.get(field)

        if (
            not isinstance(values, list)
            or len(values) > 5
        ):

            raise ValueError(
                f"Invalid response field: {field}."
            )

        result[field] = [

            validate_plan_text(value)

            for value in values
        ]

    daily_plan = content.get("daily_plan")

    if (
        not isinstance(daily_plan, list)
        or len(daily_plan) != 7
    ):

        raise ValueError(
            "Exactly seven daily activities are required."
        )

    validated_days = []

    for expected_day, item in enumerate(
        daily_plan,
        start=1
    ):

        if not isinstance(item, dict):

            raise ValueError(
                "Invalid daily activity."
            )

        day = item.get("day")

        if type(day) is not int or day != expected_day:

            raise ValueError(
                "Invalid improvement plan day sequence."
            )

        validated_days.append({

            "day": day,

            "focus": validate_plan_text(
                item.get("focus")
            ),

            "study_task": validate_plan_text(
                item.get("study_task")
            ),

            "practice_question": validate_plan_text(
                item.get("practice_question")
            ),

            "checkpoint": validate_plan_text(
                item.get("checkpoint")
            )
        })

    result["daily_plan"] = validated_days

    return result


# Generate personalized AI improvement plan
def generate_interview_improvement(
    payload,
    consent=False
):

    if consent is not True:

        return {

            "success": False,

            "message": "Consent is required."
        }

    try:

        if not isinstance(payload, dict):

            raise ValueError(
                "Invalid improvement payload."
            )

        evaluated = payload.get("evaluated_answers")

        if type(evaluated) is not int or evaluated < 1:

            raise ValueError(
                "Evaluated answers are required."
            )

        prompt = build_ai_prompt(

            "interview_improvement",

            payload
        )

        if len(prompt) > AIConfig.MAX_INPUT_CHARACTERS:

            raise ValueError(
                "Improvement context is too large."
            )

        response = generate_ai_content(

            prompt,

            consent=consent,

            task="interview_improvement"
        )

        if not response["success"]:
            return response

        result = validate_improvement_response(
            response["content"]
        )

        return {

            "success": True,

            "version": IMPROVEMENT_VERSION,

            "task": "interview_improvement",

            "provider": response.get("provider"),

            "model": response.get("model"),

            "usage": response.get("usage"),

            "data": result,

            "message": (
                "Personalized improvement plan generated."
            )
        }

    except ValueError as error:

        return {

            "success": False,

            "message": str(error)
        }

    except Exception:

        return {

            "success": False,

            "message": (
                "Unable to generate improvement plan."
            )
        }