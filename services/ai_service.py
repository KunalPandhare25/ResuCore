
import logging

from contextlib import contextmanager

from google import genai
from google.genai import types
from google.genai import errors

from utils.ai_schemas import get_ai_schema
from utils.ai_prompts import SYSTEM_INSTRUCTION

from utils.ai_config import (
    AIConfig,
    validate_ai_config
)


LOGGER = logging.getLogger(__name__)

AI_SERVICE_VERSION = "1.0"


# Create Gemini client with automatic retry
@contextmanager
def create_ai_client():

    client = genai.Client(
        api_key=AIConfig.API_KEY,
        http_options=types.HttpOptions(
            timeout=AIConfig.TIMEOUT_MS,
            retry_options=types.HttpRetryOptions(
                attempts=AIConfig.MAX_RETRY_ATTEMPTS,
                initial_delay=AIConfig.RETRY_INITIAL_DELAY,
                exp_base=AIConfig.RETRY_BACKOFF_FACTOR,
                max_delay=30.0,
                http_status_codes=sorted(
                    AIConfig.RETRYABLE_STATUS_CODES
                )
            )
        )
    )

    try:

        yield client

    finally:

        client.close()


# Create standardized error response
def create_ai_error(message, error_type):

    return {
        "success": False,
        "message": message,
        "error_type": error_type,
        "content": None
    }


# Validate generation request
def validate_ai_request(
    prompt,
    consent=False
):

    if consent is not True:

        return create_ai_error(
            "Permission is required before "
            "sending content to Gemini.",
            "consent_required"
        )

    if not isinstance(prompt, str):

        return create_ai_error(
            "Invalid AI request.",
            "invalid_input"
        )

    if not prompt.strip():

        return create_ai_error(
            "AI request cannot be empty.",
            "empty_input"
        )

    if len(prompt) > AIConfig.MAX_INPUT_CHARACTERS:

        return create_ai_error(
            "AI request exceeds the allowed "
            "input length.",
            "input_too_long"
        )

    return {
        "success": True,
        "message": "AI request is valid."
    }


# Map API errors to user-friendly responses
def handle_api_error(error):

    code = getattr(error, "code", None)

    if code == 400:

        return create_ai_error(
            "The AI request or API configuration "
            "is invalid.",
            "invalid_request"
        )

    if code == 401 or code == 403:

        return create_ai_error(
            "Gemini authentication failed. "
            "Check your API key and permissions.",
            "authentication_error"
        )

    if code == 404:

        return create_ai_error(
            "The configured Gemini model "
            "is unavailable.",
            "model_unavailable"
        )

    if code == 429:

        return create_ai_error(
            "Gemini usage limit reached. "
            "Check your API quota and billing.",
            "rate_limit"
        )

    if code == 408 or code == 504:

        return create_ai_error(
            "The AI request timed out.",
            "timeout"
        )

    if isinstance(code, int) and code >= 500:

        return create_ai_error(
            "Gemini is temporarily unavailable. "
            "Automatic retry attempts were unsuccessful. "
            "Please try again shortly.",
            "provider_error"
        )

    return create_ai_error(
        "Unable to complete the AI request.",
        "api_error"
    )


# Generate AI response
def generate_ai_content(
    prompt,
    consent=False,
    task=None
):

    configuration = validate_ai_config()

    if not configuration["success"]:

        return create_ai_error(
            configuration["message"],
            "configuration_error"
        )

    validation = validate_ai_request(
        prompt,
        consent=consent
    )

    if not validation["success"]:

        return validation

    # Configure AI generation
    generation_config = {
        "system_instruction": SYSTEM_INSTRUCTION,
        "temperature": AIConfig.TEMPERATURE,
        "max_output_tokens": AIConfig.TASK_OUTPUT_TOKENS.get(
            task,
            AIConfig.MAX_OUTPUT_TOKENS
        )
    }

    # Enable structured JSON output
    if task is not None:

        try:

            generation_config.update({
                "response_mime_type": "application/json",
                "response_json_schema": get_ai_schema(task)
            })

        except ValueError:

            return create_ai_error(
                "Unsupported AI task.",
                "invalid_task"
            )

    try:

        with create_ai_client() as client:

            response = client.models.generate_content(
                model=AIConfig.MODEL,
                contents=prompt.strip(),
                config=types.GenerateContentConfig(
                    **generation_config
                )
            )

        # Track reported token usage
        usage = response.usage_metadata

        usage_data = {
            "input_tokens": getattr(
                usage,
                "prompt_token_count",
                None
            ),
            "output_tokens": getattr(
                usage,
                "candidates_token_count",
                None
            ),
            "thinking_tokens": getattr(
                usage,
                "thoughts_token_count",
                None
            ),
            "total_tokens": getattr(
                usage,
                "total_token_count",
                None
            )
        }

        # Validate response candidates
        candidates = response.candidates or []

        if not candidates:

            return {
                **create_ai_error(
                    "Gemini did not return "
                    "a usable response.",
                    "empty_response"
                ),
                "usage": usage_data
            }

        # Validate completion status
        finish_reason = candidates[0].finish_reason

        if finish_reason != types.FinishReason.STOP:

            return {
                **create_ai_error(
                    "Gemini did not complete "
                    "the response successfully.",
                    "incomplete_response"
                ),
                "usage": usage_data
            }

        # Validate generated content
        content = response.text

        if not content or not content.strip():

            return {
                **create_ai_error(
                    "Gemini returned no usable content.",
                    "empty_response"
                ),
                "usage": usage_data
            }

        # Return successful response
        return {
            "success": True,
            "version": AI_SERVICE_VERSION,
            "provider": "Google Gemini",
            "model": AIConfig.MODEL,
            "content": content.strip(),
            "usage": usage_data,
            "message": "AI generation completed."
        }

    except errors.APIError as error:

        LOGGER.warning(
            "Gemini API error. Code: %s",
            getattr(error, "code", "unknown")
        )

        return handle_api_error(error)

    except TimeoutError:

        return create_ai_error(
            "The AI request timed out.",
            "timeout"
        )

    except Exception as error:

        LOGGER.warning(
            "AI generation failed: %s",
            type(error).__name__
        )

        return create_ai_error(
            "AI generation is currently unavailable. "
            "Check your connection and configuration.",
            "generation_error"
        )
