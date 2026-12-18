import logging

import mysql.connector

from database.password_repository import (
    create_password_reset,
    consume_password_reset,
    change_account_password
)

from services.auth_service import (
    hash_password,
    verify_password
)

from services.persistent_session_service import (
    generate_session_token,
    hash_session_token,
    valid_session_token
)

from utils.validators import (
    validate_email,
    validate_password
)

from utils.security_config import SecurityConfig


LOGGER = logging.getLogger(__name__)


RESET_REQUEST_MESSAGE = (
    "If an account exists with this email address, "
    "you will receive password reset instructions."
)


# Prepare password reset email information
def prepare_password_reset(email):

    email = email.strip().lower()

    if not validate_email(email):
        return None

    token = generate_session_token()

    try:

        recipient = create_password_reset(

            email=email,

            token_hash=hash_session_token(token),

            lifetime_seconds=(
                SecurityConfig.PASSWORD_RESET_LIFETIME
            ),

            cooldown_seconds=(
                SecurityConfig.PASSWORD_RESET_COOLDOWN
            )
        )

        if not recipient:
            return None

        return {
            "recipient": recipient,
            "token": token
        }

    except mysql.connector.Error:

        LOGGER.warning(
            "Password reset request could not be prepared."
        )

        return None


# Validate new password and confirmation
def validate_new_password(
    password,
    confirm_password
):

    valid, message = validate_password(
        password
    )

    if not valid:

        return False, message

    if password != confirm_password:

        return False, "Passwords do not match."

    return True, "Password is valid."


# Reset forgotten password
def reset_password(
    token,
    password,
    confirm_password
):

    invalid_message = (
        "This password reset link is invalid "
        "or has expired."
    )

    if not valid_session_token(token):

        return False, invalid_message

    valid, message = validate_new_password(
        password,
        confirm_password
    )

    if not valid:
        return False, message

    try:

        success = consume_password_reset(

            token_hash=hash_session_token(token),

            password_hash=hash_password(password)
        )

        if not success:

            return False, invalid_message

        LOGGER.info(
            "Password reset completed."
        )

        return (

            True,

            "Password reset successfully. "
            "Please sign in with your new password."
        )

    except mysql.connector.Error:

        LOGGER.warning(
            "Password reset database operation failed."
        )

        return (
            False,
            "Unable to reset password. Please try again."
        )


# Change password for authenticated user
def change_password(
    session_token,
    current_password,
    new_password,
    confirm_password
):

    if not valid_session_token(session_token):

        return False, "Authentication is required."

    if not current_password:

        return False, "Enter your current password."

    valid, message = validate_new_password(

        new_password,

        confirm_password
    )

    if not valid:

        return False, message

    if current_password == new_password:

        return (
            False,
            "Your new password must be different."
        )

    try:

        success = change_account_password(

            session_token_hash=(
                hash_session_token(session_token)
            ),

            current_password=current_password,

            new_password_hash=hash_password(
                new_password
            ),

            verify_password=verify_password,

            idle_timeout=(
                SecurityConfig.SESSION_IDLE_TIMEOUT
            )
        )

        if not success:

            return (
                False,
                "Unable to change password. "
                "Check your current password or session."
            )

        LOGGER.info(
            "Account password changed."
        )

        return (
            True,
            "Password changed successfully. "
            "Please sign in again."
        )

    except mysql.connector.Error:

        LOGGER.warning(
            "Password change database operation failed."
        )

        return (
            False,
            "Unable to change password. Please try again."
        )