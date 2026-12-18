import pytest

from unittest.mock import patch

from utils.security_config import SecurityConfig

from services.persistent_session_service import (
    generate_session_token,
    valid_session_token,
    hash_session_token,
    create_persistent_session,
    restore_persistent_session,
    end_persistent_session
)


@pytest.fixture
def user():

    return {
        "user_id": 1,
        "full_name": "Test User",
        "email": "test@example.com"
    }


def test_generate_session_token():

    token = generate_session_token()

    assert isinstance(token, str)

    assert len(token) == 43


def test_session_token_uniqueness():

    first = generate_session_token()

    second = generate_session_token()

    assert first != second


def test_valid_session_token():

    token = generate_session_token()

    assert valid_session_token(token) is True


@pytest.mark.parametrize(
    "token",
    [
        None,
        "",
        123,
        "invalid-token",
        "!" * 43,
        "a" * 44
    ]
)
def test_invalid_session_token(token):

    assert valid_session_token(token) is False


def test_hash_session_token():

    token = generate_session_token()

    token_hash = hash_session_token(token)

    assert len(token_hash) == 64

    assert token_hash != token


def test_consistent_token_hash():

    token = generate_session_token()

    assert (
        hash_session_token(token)
        == hash_session_token(token)
    )


def test_invalid_token_hash():

    with pytest.raises(ValueError):

        hash_session_token("invalid")


def test_create_persistent_session(user):

    user = {
        **user,
        "auth_version": 1
    }

    with patch(
        "services.persistent_session_service.create_auth_session",
        return_value=1
    ) as repository:

        token = create_persistent_session(user)

        assert valid_session_token(token)

        repository.assert_called_once_with(
            user_id=1,
            token_hash=hash_session_token(token),
            lifetime_seconds=SecurityConfig.SESSION_MAX_LIFETIME,
            auth_version=1
        )


def test_create_invalid_user_session():

    with pytest.raises(ValueError):

        create_persistent_session({})


def test_restore_persistent_session(user):

    token = generate_session_token()

    with patch(

        "services.persistent_session_service."
        "get_active_auth_session",

        return_value=user

    ) as repository:

        result = restore_persistent_session(token)

        assert result == user

        repository.assert_called_once_with(

            token_hash=hash_session_token(token),

            idle_timeout=(
                SecurityConfig.SESSION_IDLE_TIMEOUT
            )
        )


def test_restore_expired_session():

    token = generate_session_token()

    with patch(

        "services.persistent_session_service."
        "get_active_auth_session",

        return_value=None
    ):

        assert restore_persistent_session(
            token
        ) is None


def test_restore_invalid_token():

    with patch(
        "services.persistent_session_service."
        "get_active_auth_session"
    ) as repository:

        assert restore_persistent_session(
            "invalid"
        ) is None

        repository.assert_not_called()


def test_end_persistent_session():

    token = generate_session_token()

    with patch(

        "services.persistent_session_service."
        "revoke_auth_session",

        return_value=True

    ) as repository:

        assert end_persistent_session(token) is True

        repository.assert_called_once_with(
            hash_session_token(token)
        )


def test_end_invalid_session():

    with patch(
        "services.persistent_session_service."
        "revoke_auth_session"
    ) as repository:

        assert end_persistent_session(
            "invalid"
        ) is False

        repository.assert_not_called()