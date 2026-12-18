from utils.logging_config import configure_logging


LOGGER = configure_logging()


GENERAL_ERROR_MESSAGE = (
    "Something went wrong. "
    "Please refresh the page and try again."
)


# Log an application failure safely
def handle_application_error(operation, error):

    LOGGER.error(
        "%s failed: %s",
        operation,
        type(error).__name__
    )

    return GENERAL_ERROR_MESSAGE