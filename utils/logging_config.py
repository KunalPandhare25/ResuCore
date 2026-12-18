import logging


# Configure application logger
def configure_logging():

    logger = logging.getLogger("resucore")

    logger.setLevel(logging.INFO)

    logger.propagate = False

    if not logger.handlers:

        handler = logging.StreamHandler()

        formatter = logging.Formatter(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(name)s | "
            "%(message)s"
        )

        handler.setFormatter(formatter)

        logger.addHandler(handler)

    return logger