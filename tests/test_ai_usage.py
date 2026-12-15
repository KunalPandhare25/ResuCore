from unittest.mock import Mock, patch
from utils.ai_config import AIConfig

from services.ai_usage_service import (
    valid_user_id,
    normalize_usage,
    execute_managed_ai,
    fetch_ai_usage
)


def test_valid_user():

    assert valid_user_id(1)


def test_invalid_user():

    assert not valid_user_id(None)

    assert not valid_user_id(True)

    assert not valid_user_id(-1)


def test_usage_normalization():

    result = normalize_usage({
        "input_tokens": 100,
        "total_tokens": 150
    })

    assert result["input_tokens"] == 100

    assert result["total_tokens"] == 150

    assert result["output_tokens"] is None


def test_invalid_token_values():

    result = normalize_usage({
        "input_tokens": -1,
        "output_tokens": True,
        "total_tokens": "100"
    })

    assert result["input_tokens"] is None

    assert result["output_tokens"] is None

    assert result["total_tokens"] is None


def test_managed_consent_required():

    generator = Mock()

    result = execute_managed_ai(
        1,
        "feedback",
        generator,
        consent=False
    )

    assert not result["success"]

    generator.assert_not_called()


def test_invalid_managed_task():

    generator = Mock()

    result = execute_managed_ai(
        1,
        "invalid",
        generator,
        consent=True
    )

    assert not result["success"]

    generator.assert_not_called()


@patch(
    "services.ai_usage_service.validate_ai_config",
    return_value={"success": True}
)
@patch(
    "services.ai_usage_service.reserve_ai_request",
    return_value=None
)
def test_daily_limit(
    mock_reserve,
    mock_config
):

    generator = Mock()

    result = execute_managed_ai(
        1,
        "feedback",
        generator,
        consent=True
    )

    assert result["error_type"] == "daily_limit"

    generator.assert_not_called()


@patch(
    "services.ai_usage_service.validate_ai_config",
    return_value={"success": True}
)
@patch(
    "services.ai_usage_service.reserve_ai_request",
    return_value=10
)
@patch(
    "services.ai_usage_service.complete_ai_request",
    return_value=True
)
def test_successful_managed_generation(
    mock_complete,
    mock_reserve,
    mock_config
):

    generator = Mock(
        return_value={
            "success": True,
            "usage": {
                "total_tokens": 100
            }
        }
    )

    result = execute_managed_ai(
        1,
        "summary",
        generator,
        consent=True
    )

    assert result["success"]

    assert result["request_id"] == 10

    assert result["usage_recorded"]

    generator.assert_called_once()

    mock_complete.assert_called_once()


@patch(
    "services.ai_usage_service.validate_ai_config",
    return_value={"success": True}
)
@patch(
    "services.ai_usage_service.reserve_ai_request",
    return_value=11
)
@patch(
    "services.ai_usage_service.complete_ai_request",
    return_value=True
)
def test_failed_managed_generation(
    mock_complete,
    mock_reserve,
    mock_config
):

    generator = Mock(
        return_value={
            "success": False,
            "error_type": "timeout"
        }
    )

    result = execute_managed_ai(
        1,
        "feedback",
        generator,
        consent=True
    )

    assert not result["success"]

    assert mock_complete.call_args.args[2] == (
        "failed"
    )


@patch(
    "services.ai_usage_service.validate_ai_config",
    return_value={"success": True}
)
@patch(
    "services.ai_usage_service.reserve_ai_request",
    side_effect=RuntimeError("Database unavailable")
)
def test_database_failure_blocks_generation(
    mock_reserve,
    mock_config
):

    generator = Mock()

    result = execute_managed_ai(
        1,
        "summary",
        generator,
        consent=True
    )

    assert not result["success"]

    generator.assert_not_called()


@patch(
    "services.ai_usage_service.get_ai_usage_statistics",
    return_value={
        "daily_requests": 5
    }
)
def test_remaining_requests(mock_stats):

    result = fetch_ai_usage(1)

    assert result["success"]

    assert result["statistics"][
        "remaining_requests"
    ] == AIConfig.DAILY_REQUEST_LIMIT - 5


@patch(
    "services.ai_usage_service.get_ai_usage_statistics",
    side_effect=RuntimeError("Unavailable")
)
def test_usage_statistics_failure(mock_stats):

    result = fetch_ai_usage(1)

    assert not result["success"]