import json

from services.ai_service import generate_ai_content

from services.career_action_service import ACTION_ROUTES

from utils.ai_config import AIConfig

from utils.ai_prompts import build_ai_prompt


INSIGHTS_VERSION = "1.0"


# Prepare AI insights payload
def prepare_insights_payload(
    center,
    target_role=""
):

    if not isinstance(target_role, str):

        raise ValueError(
            "Invalid target role."
        )

    target_role = target_role.strip()

    if len(target_role) > 150:

        raise ValueError(
            "Target role is too long."
        )

    return {

        "target_role": target_role,

        "career_summary": center["context"],

        "allowed_action_ids": [

            item["action_id"]

            for item in center["actions"]
        ]
    }


# Validate generated text
def validate_insight_text(value):

    if (
        not isinstance(value, str)
        or not value.strip()
        or len(value) > 1500
    ):

        raise ValueError(
            "Invalid career insight content."
        )

    return value.strip()


# Validate AI-generated career insights
def validate_career_insights(
    content,
    allowed_actions
):

    if isinstance(content, str):

        try:

            content = json.loads(content)

        except json.JSONDecodeError:

            raise ValueError(
                "Invalid career insights JSON."
            )

    if not isinstance(content, dict):

        raise ValueError(
            "Invalid career insights response."
        )

    overview = validate_insight_text(
        content.get("overview")
    )

    priorities = content.get("priorities")

    if (
        not isinstance(priorities, list)
        or not 1 <= len(priorities) <= 4
    ):

        raise ValueError(
            "Invalid career priority count."
        )

    used_actions = set()

    validated = []

    for item in priorities:

        if not isinstance(item, dict):

            raise ValueError(
                "Invalid career priority."
            )

        action_id = item.get("action_id")

        if (
            not isinstance(action_id, str)

            or action_id not in allowed_actions

            or action_id not in ACTION_ROUTES

            or action_id in used_actions
        ):

            raise ValueError(
                "Invalid or duplicate career action."
            )

        steps = item.get("steps")

        if (
            not isinstance(steps, list)
            or not 1 <= len(steps) <= 3
        ):

            raise ValueError(
                "Invalid career action steps."
            )

        validated.append({

            "action_id": action_id,

            "title": validate_insight_text(
                item.get("title")
            ),

            "rationale": validate_insight_text(
                item.get("rationale")
            ),

            "steps": [

                validate_insight_text(step)

                for step in steps
            ],

            "checkpoint": validate_insight_text(
                item.get("checkpoint")
            )
        })

        used_actions.add(action_id)

    review_notes = content.get(
        "review_notes"
    )

    if (
        not isinstance(review_notes, list)
        or len(review_notes) > 4
    ):

        raise ValueError(
            "Invalid career review notes."
        )

    return {

        "overview": overview,

        "priorities": validated,

        "review_notes": [

            validate_insight_text(item)

            for item in review_notes
        ]
    }


# Generate personalized career insights
def generate_career_insights(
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
                "Invalid career insights payload."
            )

        allowed_actions = payload.get(
            "allowed_action_ids"
        )

        if (
            not isinstance(allowed_actions, list)

            or not allowed_actions

            or any(

                action not in ACTION_ROUTES

                for action in allowed_actions
            )
        ):

            raise ValueError(
                "Invalid allowed career actions."
            )

        prompt = build_ai_prompt(

            "career_insights",

            payload
        )

        if len(prompt) > AIConfig.MAX_INPUT_CHARACTERS:

            raise ValueError(
                "Career information exceeds the input limit."
            )

        response = generate_ai_content(

            prompt,

            consent=consent,

            task="career_insights"
        )

        if not response["success"]:
            return response

        result = validate_career_insights(

            response["content"],

            allowed_actions
        )

        return {

            "success": True,

            "task": "career_insights",

            "version": INSIGHTS_VERSION,

            "provider": response.get("provider"),

            "model": response.get("model"),

            "usage": response.get("usage"),

            "data": result,

            "message": (
                "Personalized career insights generated."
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
                "Unable to generate career insights."
            )
        }