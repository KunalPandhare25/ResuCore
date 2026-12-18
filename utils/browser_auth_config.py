import os

from urllib.parse import urlsplit

from config import Config


class BrowserAuthConfig:

    APP_URL = os.getenv(
        "RC_APP_URL",
        "http://127.0.0.1:8501"
    ).rstrip("/")

    AUTH_URL = os.getenv(
        "RC_AUTH_URL",
        "http://127.0.0.1:8001"
    ).rstrip("/")

    PRODUCTION = (
        Config.APP_ENV.lower()
        == "production"
    )

    COOKIE_SECURE = PRODUCTION

    SESSION_COOKIE = (
        "__Host-resucore_session"
        if PRODUCTION
        else "resucore_dev_session"
    )

    CSRF_COOKIE = (
        "__Host-resucore_csrf"
        if PRODUCTION
        else "resucore_dev_csrf"
    )


# Validate browser authentication configuration
def validate_browser_auth_config():

    app_url = urlsplit(
        BrowserAuthConfig.APP_URL
    )

    auth_url = urlsplit(
        BrowserAuthConfig.AUTH_URL
    )

    if app_url.hostname != auth_url.hostname:

        raise RuntimeError(
            "Application and authentication hostnames "
            "must match."
        )

    if BrowserAuthConfig.PRODUCTION:

        if (
            app_url.scheme != "https"
            or auth_url.scheme != "https"
        ):

            raise RuntimeError(
                "Production authentication requires HTTPS."
            )

        if app_url.netloc != auth_url.netloc:

            raise RuntimeError(
                "Production requires a shared application origin."
            )

    else:

        if app_url.hostname not in {
            "127.0.0.1",
            "localhost"
        }:

            raise RuntimeError(
                "Development authentication must use "
                "a local hostname."
            )