import math
import time

from utils.security_config import SecurityConfig


# Initialize application session state
def initialize_session(state):

    defaults = {
        "user": None,
        "auth_mode": "login",
        "current_page": "dashboard",
        "rc_theme_mode": "light"
    }

    for key, value in defaults.items():

        if key not in state:
            state[key] = value


# Validate authenticated user information
def valid_session_user(user):

    if not isinstance(user, dict):
        return False

    user_id = user.get("user_id")

    full_name = user.get("full_name")

    email = user.get("email")

    return (
        type(user_id) is int
        and user_id > 0
        and isinstance(full_name, str)
        and bool(full_name.strip())
        and isinstance(email, str)
        and bool(email.strip())
    )


# Clear authenticated session and private data
def clear_user_session(state, message=None):

    theme = state.get(
        "rc_theme_mode",
        "light"
    )

    if theme not in {"light", "dark"}:
        theme = "light"

    state.clear()

    initialize_session(state)

    state["rc_theme_mode"] = theme

    if message:
        state["auth_notice"] = message


# Start authenticated session
def start_session(state, user, now=None):

    if not valid_session_user(user):

        raise ValueError(
            "Invalid authenticated user."
        )

    if now is None:
        now = time.monotonic()

    clear_user_session(state)

    state["user"] = {
        "user_id": user["user_id"],
        "full_name": user["full_name"],
        "email": user["email"]
    }

    state["session_started_at"] = now

    state["session_last_activity"] = now

    state["session_user_id"] = user["user_id"]


# Validate session timestamp
def valid_timestamp(value):

    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
        and value >= 0
    )


# Determine authenticated session status
def get_session_status(state, now=None):

    user = state.get("user")

    if user is None:
        return "anonymous"

    if not valid_session_user(user):
        return "invalid"

    if now is None:
        now = time.monotonic()

    started_at = state.get(
        "session_started_at"
    )

    last_activity = state.get(
        "session_last_activity"
    )

    session_user_id = state.get(
        "session_user_id"
    )

    if session_user_id != user["user_id"]:
        return "invalid"

    if not valid_timestamp(started_at):
        return "invalid"

    if not valid_timestamp(last_activity):
        return "invalid"

    if not started_at <= last_activity <= now:
        return "invalid"

    session_age = now - started_at

    idle_duration = now - last_activity

    if session_age >= SecurityConfig.SESSION_MAX_LIFETIME:

        return "maximum_lifetime"

    if idle_duration >= SecurityConfig.SESSION_IDLE_TIMEOUT:

        return "inactive"

    return "active"


# Validate session and refresh activity
def refresh_session(state, now=None):

    if now is None:
        now = time.monotonic()

    status = get_session_status(
        state,
        now
    )

    if status == "active":

        state["session_last_activity"] = now

        return True

    if status == "anonymous":
        return False

    if status == "inactive":

        message = (
            "Your session expired due to inactivity. "
            "Please sign in again."
        )

    elif status == "maximum_lifetime":

        message = (
            "Your maximum session lifetime has ended. "
            "Please sign in again."
        )

    else:

        message = (
            "Your session is no longer valid. "
            "Please sign in again."
        )

    clear_user_session(
        state,
        message=message
    )

    return False