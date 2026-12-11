from database.ai_repository import (
    save_ai_generation,
    get_ai_generations,
    get_ai_generation,
    delete_ai_generation
)

from services.ai_usage_service import (
    valid_user_id
)


TASK_LABELS = {
    "feedback": "Resume Feedback",
    "summary": "Professional Summary",
    "smart_rewrite": "Smart Rewrite",
    "job_tailoring": "Job-Specific Tailoring"
}


# Validate saved generation identifier
def valid_generation_id(value):

    return (
        isinstance(value, int)
        and not isinstance(value, bool)
        and value > 0
    )


# Save approved AI result
def save_generation(
    user_id,
    response,
    title
):

    if not valid_user_id(user_id):

        return {
            "success": False,
            "message": "Authentication required."
        }

    if not response or not response.get("success"):

        return {
            "success": False,
            "message": "Completed AI result required."
        }

    request_id = response.get(
        "request_id"
    )

    if not valid_generation_id(request_id):

        return {
            "success": False,
            "message": "Tracked AI request required."
        }

    if not isinstance(title, str):

        return {
            "success": False,
            "message": "Invalid result title."
        }

    title = title.strip()

    if not title or len(title) > 150:

        return {
            "success": False,
            "message": "Enter a valid result title."
        }

    # Store generated results rather than raw prompts
    report = {
        "success": True,
        "version": response.get("version"),
        "task": response.get("task"),
        "mode": response.get("mode"),
        "provider": response.get("provider"),
        "model": response.get("model"),
        "data": response.get("data", {}),
        "usage": response.get("usage", {}),
        "disclaimer": response.get("disclaimer")
    }

    if "final_edited_content" in response:

        report["final_edited_content"] = (
            response["final_edited_content"]
        )

    try:

        generation_id = save_ai_generation(
            user_id,
            request_id,
            title,
            report
        )

        if generation_id is None:

            return {
                "success": False,
                "message": (
                    "The associated AI request "
                    "is unavailable."
                )
            }

        return {
            "success": True,
            "generation_id": generation_id,
            "message": "AI result saved successfully."
        }

    except Exception:

        return {
            "success": False,
            "message": "Unable to save AI result."
        }


# Fetch AI generation history
def fetch_ai_history(user_id):

    if not valid_user_id(user_id):

        return {
            "success": False,
            "message": "Authentication required."
        }

    try:

        return {
            "success": True,
            "records": get_ai_generations(user_id)
        }

    except Exception:

        return {
            "success": False,
            "message": "Unable to load AI history."
        }


# Fetch individual saved generation
def fetch_ai_generation(
    user_id,
    generation_id
):

    if (
        not valid_user_id(user_id)
        or not valid_generation_id(generation_id)
    ):

        return {
            "success": False,
            "message": "Invalid request."
        }

    try:

        record = get_ai_generation(
            user_id,
            generation_id
        )

        if record is None:

            return {
                "success": False,
                "message": "AI result not found."
            }

        return {
            "success": True,
            "record": record
        }

    except Exception:

        return {
            "success": False,
            "message": "Unable to retrieve AI result."
        }


# Remove saved AI generation
def remove_ai_generation(
    user_id,
    generation_id
):

    if (
        not valid_user_id(user_id)
        or not valid_generation_id(generation_id)
    ):

        return {
            "success": False,
            "message": "Invalid request."
        }

    try:

        deleted = delete_ai_generation(
            user_id,
            generation_id
        )

        return {
            "success": deleted,
            "message": (
                "AI result deleted successfully."
                if deleted
                else "AI result not found."
            )
        }

    except Exception:

        return {
            "success": False,
            "message": "Unable to delete AI result."
        }