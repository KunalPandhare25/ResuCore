import logging

from utils.ai_config import (
    AIConfig,
    validate_ai_config
)

from utils.ai_schemas import AI_SCHEMAS

from database.ai_repository import (
    reserve_ai_request,
    complete_ai_request,
    get_ai_usage_statistics
)


LOGGER = logging.getLogger(__name__)


# Validate authenticated user identifier
def valid_user_id(user_id):

    return (
        isinstance(user_id, int)
        and not isinstance(user_id, bool)
        and user_id > 0
    )


# Normalize reported token metadata
def normalize_usage(usage):

    usage = usage or {}

    result = {}

    for field in [
        "input_tokens",
        "output_tokens",
        "thinking_tokens",
        "total_tokens"
    ]:

        value = usage.get(field)

        result[field] = (
            value
            if isinstance(value, int)
            and not isinstance(value, bool)
            and value >= 0
            else None
        )

    return result


# Execute AI generation with persistent quota
def execute_managed_ai(
    user_id,
    task,
    generator,
    consent=False
):

    if not valid_user_id(user_id):

        return {
            "success": False,
            "message": "Authentication required."
        }

    if consent is not True:

        return {
            "success": False,
            "message": "Permission is required."
        }

    if task not in AI_SCHEMAS:

        return {
            "success": False,
            "message": "Invalid AI task."
        }

    configuration = validate_ai_config()

    if not configuration["success"]:

        return configuration

    try:

        request_id = reserve_ai_request(
            user_id,
            task,
            AIConfig.MODEL,
            AIConfig.DAILY_REQUEST_LIMIT
        )

    except Exception as error:

        LOGGER.warning(
            "AI quota reservation failed: %s",
            type(error).__name__
        )

        return {
            "success": False,
            "message": (
                "AI usage verification is unavailable. "
                "Please try again later."
            )
        }

    if request_id is None:

        return {
            "success": False,
            "error_type": "daily_limit",
            "message": (
                "Your daily AI request limit "
                "has been reached."
            )
        }

    try:

        response = generator()

        if not isinstance(response, dict):

            raise ValueError(
                "Invalid generator response."
            )

    except Exception as error:

        LOGGER.warning(
            "Managed generation failed: %s",
            type(error).__name__
        )

        response = {
            "success": False,
            "error_type": "generation_error",
            "message": "AI generation failed."
        }

    success = response.get("success") is True

    status = (
        "success" if success else "failed"
    )

    usage = normalize_usage(
        response.get("usage")
    )

    error_type = (
        None
        if success
        else str(
            response.get(
                "error_type",
                "generation_error"
            )
        )[:100]
    )

    try:

        recorded = complete_ai_request(
            user_id,
            request_id,
            status,
            usage,
            error_type
        )

        if not recorded:

            raise RuntimeError(
                "AI request metadata not updated."
            )

    except Exception as error:

        LOGGER.warning(
            "AI usage recording failed: %s",
            type(error).__name__
        )

        return {
            **response,
            "usage_recorded": False,
            "usage_warning": (
                "The result was generated, but "
                "its usage record could not be completed. "
                "Permanent saving is unavailable."
            )
        }

    return {
        **response,
        "request_id": request_id,
        "usage_recorded": True
    }


# Fetch user usage overview
def fetch_ai_usage(user_id):

    if not valid_user_id(user_id):

        return {
            "success": False,
            "message": "Authentication required."
        }

    try:

        stats = get_ai_usage_statistics(
            user_id
        )

        stats["daily_limit"] = (
            AIConfig.DAILY_REQUEST_LIMIT
        )

        stats["remaining_requests"] = max(
            0,
            AIConfig.DAILY_REQUEST_LIMIT
            - stats["daily_requests"]
        )

        return {
            "success": True,
            "statistics": stats
        }

    except Exception:

        return {
            "success": False,
            "message": (
                "Unable to load AI usage statistics."
            )
        }