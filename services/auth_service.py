import bcrypt
import mysql.connector

from database.repository import (
    get_user_by_email,
    create_user
)

from utils.validators import (
    validate_name,
    validate_email,
    validate_password
)

import logging

from database.security_repository import (
    locked_login_attempt,
    update_login_attempt,
    reset_login_attempt
)

from services.security_service import (
    generate_login_key,
    is_login_locked,
    record_failed_login
)

# Hash password
def hash_password(password):
    password_bytes = password.encode("utf-8")

    hashed = bcrypt.hashpw(
        password_bytes,
        bcrypt.gensalt()
    )

    return hashed.decode("utf-8")

LOGGER = logging.getLogger(__name__)


# Dummy password hash for unknown accounts
DUMMY_PASSWORD_HASH = bcrypt.hashpw(
    b"resucore-placeholder",
    bcrypt.gensalt()
).decode("utf-8")


# Verify password
def verify_password(password, password_hash):
    try:
        password_bytes = password.encode("utf-8")

        if len(password_bytes) > 72:
            return False

        return bcrypt.checkpw(
            password_bytes,
            password_hash.encode("utf-8")
        )

    except (ValueError, TypeError):
        return False


# Register user
def register_user(full_name, email, password, confirm_password):
    full_name = full_name.strip()
    email = email.strip().lower()

    if not validate_name(full_name):
        return False, "Please enter a valid full name."

    if not validate_email(email):
        return False, "Please enter a valid email address."

    valid, message = validate_password(password)

    if not valid:
        return False, message

    if password != confirm_password:
        return False, "Passwords do not match."

    try:
        password_hash = hash_password(password)

        create_user(
            full_name,
            email,
            password_hash
        )

        return True, "Account created successfully."

    except mysql.connector.IntegrityError as error:
        if error.errno == 1062:
            return False, "Unable to register with this email."

        return False, "Registration failed. Please try again."

    except mysql.connector.Error:
        return False, "Database unavailable. Please try again."


# Authenticate user with persistent login protection
def login_user(email, password):

    email = email.strip().lower()

    invalid_message = (
        "Invalid email or password."
    )

    locked_message = (
        "Too many login attempts. "
        "Please try again later."
    )

    if not validate_email(email) or not password:

        return False, invalid_message, None

    try:

        user = get_user_by_email(email)

        # Use canonical account email when available
        identity = (
            user["email"]
            if user
            else email
        )

        login_key = generate_login_key(
            identity
        )

        with locked_login_attempt(login_key) as (
            cursor,
            record,
            now
        ):

            # Reject temporarily restricted logins
            if is_login_locked(record, now):

                LOGGER.info(
                    "Authentication temporarily restricted."
                )

                return False, locked_message, None

            password_hash = (

                user["password_hash"]

                if user

                else DUMMY_PASSWORD_HASH
            )

            password_valid = verify_password(
                password,
                password_hash
            )

            if not user or not password_valid:

                attempt = record_failed_login(
                    record,
                    now
                )

                update_login_attempt(
                    cursor,
                    login_key,
                    attempt
                )

                LOGGER.info(
                    "Authentication failed."
                )

                if is_login_locked(attempt, now):

                    return False, locked_message, None

                return False, invalid_message, None

            # Successful authentication
            reset_login_attempt(
                cursor,
                login_key
            )

            authenticated_user = {
                "user_id": user["user_id"],
                "full_name": user["full_name"],
                "email": user["email"],
                "auth_version": user["auth_version"]
            }

        LOGGER.info(
            "Authentication successful."
        )

        return (
            True,
            "Login successful.",
            authenticated_user
        )

    except mysql.connector.Error:

        LOGGER.warning(
            "Authentication database operation failed."
        )

        return (
            False,
            "Database unavailable. Please try again.",
            None
        )