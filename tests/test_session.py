import pytest

from utils.security_config import SecurityConfig

from services.session_service import (
    initialize_session,
    valid_session_user,
    start_session,
    get_session_status,
    refresh_session,
    clear_user_session
)


@pytest.fixture
def user():

    return {
        "user_id": 1,
        "full_name": "Test User",
        "email": "test@example.com"
    }


@pytest.fixture
def state(user):

    data = {}

    initialize_session(data)

    start_session(
        data,
        user,
        now=1000
    )

    return data


def test_initialize_session():

    data = {}

    initialize_session(data)

    assert data["user"] is None

    assert data["auth_mode"] == "login"

    assert data["current_page"] == "dashboard"


def test_valid_session_user(user):

    assert valid_session_user(user) is True


def test_invalid_session_user():

    assert valid_session_user(None) is False

    assert valid_session_user({}) is False


def test_authenticated_session(state):

    assert state["user"]["user_id"] == 1

    assert state["session_started_at"] == 1000

    assert state["session_last_activity"] == 1000


def test_active_session(state):

    assert get_session_status(
        state,
        now=1100
    ) == "active"


def test_anonymous_session():

    assert get_session_status(
        {},
        now=1000
    ) == "anonymous"


def test_inactivity_timeout(state):

    now = (
        1000
        + SecurityConfig.SESSION_IDLE_TIMEOUT
    )

    assert get_session_status(
        state,
        now=now
    ) == "inactive"


def test_maximum_session_lifetime(state):

    now = (
        1000
        + SecurityConfig.SESSION_MAX_LIFETIME
    )

    state["session_last_activity"] = now - 10

    assert get_session_status(
        state,
        now=now
    ) == "maximum_lifetime"


def test_refresh_session(state):

    assert refresh_session(
        state,
        now=1200
    ) is True

    assert state["session_last_activity"] == 1200


def test_expired_session_cleanup(state):

    state["private_resume_data"] = "Sensitive data"

    now = (
        1000
        + SecurityConfig.SESSION_IDLE_TIMEOUT
    )

    assert refresh_session(
        state,
        now=now
    ) is False

    assert state["user"] is None

    assert "private_resume_data" not in state

    assert "auth_notice" in state


def test_missing_session_timestamp(state):

    state.pop("session_started_at")

    assert get_session_status(
        state,
        now=1100
    ) == "invalid"


def test_mismatched_session_user(state):

    state["session_user_id"] = 99

    assert get_session_status(
        state,
        now=1100
    ) == "invalid"


def test_logout_cleanup(state):

    state["resume_analysis"] = {
        "skills": ["Python"]
    }

    clear_user_session(state)

    assert state["user"] is None

    assert "resume_analysis" not in state

    assert "session_started_at" not in state

    assert "session_last_activity" not in state


def test_preserve_theme_after_logout(state):

    state["rc_theme_mode"] = "dark"

    clear_user_session(state)

    assert state["rc_theme_mode"] == "dark"

    assert state["user"] is None


def test_new_login_clears_previous_data(state, user):

    state["old_resume_data"] = "Private information"

    start_session(
        state,
        user,
        now=1200
    )

    assert "old_resume_data" not in state

    assert state["session_started_at"] == 1200


def test_invalid_session_start():

    with pytest.raises(ValueError):

        start_session(
            {},
            {},
            now=1000
        )


def test_absolute_timeout_not_reset_on_activity(state):

    refresh_session(
        state,
        now=1200
    )

    assert state["session_started_at"] == 1000

    assert state["session_last_activity"] == 1200