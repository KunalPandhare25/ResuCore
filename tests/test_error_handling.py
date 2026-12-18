from unittest.mock import patch

from utils.logging_config import configure_logging

from utils.error_handler import (
    handle_application_error,
    GENERAL_ERROR_MESSAGE
)


# Verify logger reuse
def test_logger_reuse():

    first = configure_logging()

    second = configure_logging()

    assert first is second


# Prevent duplicate logging handlers
def test_logger_handlers():

    logger = configure_logging()

    handler_count = len(logger.handlers)

    configure_logging()

    assert len(logger.handlers) == handler_count


# Verify user-friendly error message
def test_application_error():

    result = handle_application_error(
        "Dashboard",
        RuntimeError("Internal failure")
    )

    assert result == GENERAL_ERROR_MESSAGE


# Verify sensitive error details are excluded
def test_sensitive_error_details():

    with patch(
        "utils.error_handler.LOGGER.error"
    ) as logger:

        result = handle_application_error(
            "Database",
            RuntimeError("private-secret-value")
        )

        logger.assert_called_once_with(
            "%s failed: %s",
            "Database",
            "RuntimeError"
        )

        assert "private-secret-value" not in result