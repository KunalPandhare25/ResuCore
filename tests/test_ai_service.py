
from contextlib import nullcontext
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from google.genai import types

from utils.ai_config import (
    AIConfig,
    validate_ai_config
)

from services.ai_service import (
    validate_ai_request,
    generate_ai_content,
    handle_api_error
)


# Create mock Gemini response
def create_mock_response(
    content="Example AI response."
):

    return SimpleNamespace(

        text=content,

        candidates=[
            SimpleNamespace(
                finish_reason=types.FinishReason.STOP
            )
        ],

        usage_metadata=SimpleNamespace(
            prompt_token_count=20,
            candidates_token_count=30,
            total_token_count=50
        )
    )


# Test disabled AI configuration
def test_disabled_ai():

    with patch.object(
        AIConfig,
        "ENABLED",
        False
    ):

        result = validate_ai_config()

    assert not result["success"]


# Test missing API key
def test_missing_api_key():

    with patch.multiple(
        AIConfig,
        ENABLED=True,
        API_KEY=""
    ):

        result = validate_ai_config()

    assert not result["success"]


# Test missing model
def test_missing_model():

    with patch.multiple(
        AIConfig,
        ENABLED=True,
        API_KEY="test-key",
        MODEL=""
    ):

        result = validate_ai_config()

    assert not result["success"]


# Test valid configuration
def test_valid_configuration():

    with patch.multiple(
        AIConfig,
        ENABLED=True,
        API_KEY="test-key",
        MODEL="test-model"
    ):

        result = validate_ai_config()

    assert result["success"]

    assert result["model"] == "test-model"


# Test permission requirement
def test_consent_required():

    result = validate_ai_request(
        "Explain Python.",
        consent=False
    )

    assert not result["success"]

    assert (
        result["error_type"]
        == "consent_required"
    )


# Test invalid request
def test_invalid_request():

    result = validate_ai_request(
        None,
        consent=True
    )

    assert not result["success"]


# Test empty request
def test_empty_request():

    result = validate_ai_request(
        "",
        consent=True
    )

    assert (
        result["error_type"]
        == "empty_input"
    )


# Test oversized request
def test_oversized_request():

    prompt = "A" * (
        AIConfig.MAX_INPUT_CHARACTERS + 1
    )

    result = validate_ai_request(
        prompt,
        consent=True
    )

    assert (
        result["error_type"]
        == "input_too_long"
    )


# Test valid request
def test_valid_request():

    result = validate_ai_request(
        "Explain Python.",
        consent=True
    )

    assert result["success"]


# Test successful AI generation
def test_successful_generation():

    client = MagicMock()

    client.models.generate_content.return_value = (
        create_mock_response()
    )

    with patch(
        "services.ai_service.validate_ai_config",
        return_value={"success": True}
    ):

        with patch(
            "services.ai_service.create_ai_client",
            return_value=nullcontext(client)
        ):

            result = generate_ai_content(
                "Explain Python.",
                consent=True
            )

    assert result["success"]

    assert (
        result["content"]
        == "Example AI response."
    )

    assert result["usage"]["total_tokens"] == 50

    client.models.generate_content.assert_called_once()


# Test blocked request without consent
def test_no_api_call_without_consent():

    with patch(
        "services.ai_service.validate_ai_config",
        return_value={"success": True}
    ):

        with patch(
            "services.ai_service.create_ai_client"
        ) as mock_client:

            result = generate_ai_content(
                "Explain Python.",
                consent=False
            )

    assert not result["success"]

    mock_client.assert_not_called()


# Test empty generated response
def test_empty_response():

    client = MagicMock()

    client.models.generate_content.return_value = (
        create_mock_response("")
    )

    with patch(
        "services.ai_service.validate_ai_config",
        return_value={"success": True}
    ):

        with patch(
            "services.ai_service.create_ai_client",
            return_value=nullcontext(client)
        ):

            result = generate_ai_content(
                "Explain Python.",
                consent=True
            )

    assert not result["success"]

    assert (
        result["error_type"]
        == "empty_response"
    )


# Test incomplete generated response
def test_incomplete_response():

    client = MagicMock()

    response = create_mock_response()

    response.candidates[0].finish_reason = (
        types.FinishReason.MAX_TOKENS
    )

    client.models.generate_content.return_value = (
        response
    )

    with patch(
        "services.ai_service.validate_ai_config",
        return_value={"success": True}
    ):

        with patch(
            "services.ai_service.create_ai_client",
            return_value=nullcontext(client)
        ):

            result = generate_ai_content(
                "Explain Python.",
                consent=True
            )

    assert not result["success"]

    assert (
        result["error_type"]
        == "incomplete_response"
    )


# Test authentication failure
def test_authentication_error():

    result = handle_api_error(
        SimpleNamespace(code=403)
    )

    assert (
        result["error_type"]
        == "authentication_error"
    )


# Test model unavailable
def test_model_unavailable():

    result = handle_api_error(
        SimpleNamespace(code=404)
    )

    assert (
        result["error_type"]
        == "model_unavailable"
    )


# Test API rate limit
def test_rate_limit():

    result = handle_api_error(
        SimpleNamespace(code=429)
    )

    assert (
        result["error_type"]
        == "rate_limit"
    )


# Test provider failure
def test_provider_error():

    result = handle_api_error(
        SimpleNamespace(code=503)
    )

    assert (
        result["error_type"]
        == "provider_error"
    )


# Test connection failure
def test_connection_failure():

    with patch(
        "services.ai_service.validate_ai_config",
        return_value={"success": True}
    ):

        with patch(
            "services.ai_service.create_ai_client",
            side_effect=ConnectionError(
                "Network unavailable"
            )
        ):

            result = generate_ai_content(
                "Explain Python.",
                consent=True
            )

    assert not result["success"]

    assert (
        result["error_type"]
        == "generation_error"
    )
