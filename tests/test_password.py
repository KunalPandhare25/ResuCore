from unittest.mock import patch

from services.password_service import (
    prepare_password_reset,
    validate_new_password,
    reset_password,
    change_password
)

from services.persistent_session_service import (
    generate_session_token
)


def test_valid_new_password():

    valid, _ = validate_new_password(
        "Secure@123",
        "Secure@123"
    )

    assert valid is True


def test_short_new_password():

    valid, _ = validate_new_password(
        "Test1",
        "Test1"
    )

    assert valid is False


def test_password_mismatch():

    valid, _ = validate_new_password(
        "Secure@123",
        "Different@123"
    )

    assert valid is False


def test_invalid_email():

    with patch(
        "services.password_service.create_password_reset"
    ) as repository:

        assert prepare_password_reset(
            "invalid-email"
        ) is None

        repository.assert_not_called()


def test_password_reset_preparation():

    with patch(

        "services.password_service.create_password_reset",

        return_value="test@example.com"

    ):

        result = prepare_password_reset(
            "test@example.com"
        )

        assert result["recipient"] == "test@example.com"

        assert len(result["token"]) == 43


def test_unknown_account():

    with patch(

        "services.password_service.create_password_reset",

        return_value=None

    ):

        assert prepare_password_reset(
            "unknown@example.com"
        ) is None


def test_invalid_reset_token():

    with patch(
        "services.password_service.consume_password_reset"
    ) as repository:

        success, _ = reset_password(

            "invalid-token",

            "Secure@123",

            "Secure@123"
        )

        assert success is False

        repository.assert_not_called()


def test_successful_password_reset():

    token = generate_session_token()

    with patch(

        "services.password_service.consume_password_reset",

        return_value=True

    ):

        success, _ = reset_password(

            token,

            "Secure@123",

            "Secure@123"
        )

        assert success is True


def test_expired_or_used_token():

    token = generate_session_token()

    with patch(

        "services.password_service.consume_password_reset",

        return_value=False

    ):

        success, _ = reset_password(

            token,

            "Secure@123",

            "Secure@123"
        )

        assert success is False


def test_change_password_without_session():

    success, _ = change_password(

        None,

        "Previous@123",

        "Secure@123",

        "Secure@123"
    )

    assert success is False


def test_same_password():

    token = generate_session_token()

    success, _ = change_password(

        token,

        "Secure@123",

        "Secure@123",

        "Secure@123"
    )

    assert success is False


def test_successful_password_change():

    token = generate_session_token()

    with patch(

        "services.password_service.change_account_password",

        return_value=True

    ):

        success, _ = change_password(

            token,

            "Previous@123",

            "Secure@123",

            "Secure@123"
        )

        assert success is True