import hashlib
import re
import secrets

from database.session_repository import (
    create_auth_session,
    get_active_auth_session,
    revoke_auth_session
)

from services.session_service import (
    valid_session_user
)

from utils.security_config import (
    SecurityConfig
)


# Session creation exception
class SessionCreationError(RuntimeError):

    pass


# Generate cryptographically secure session token
def generate_session_token():

    return secrets.token_urlsafe(32)


# Validate session token format
def valid_session_token(token):

    return (
        isinstance(token, str)

        and bool(
            re.fullmatch(
                r"[A-Za-z0-9_-]{43}",
                token
            )
        )
    )


# Hash session token for database storage
def hash_session_token(token):

    if not valid_session_token(token):

        raise ValueError(
            "Invalid session token."
        )

    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


# Create persistent authenticated session
def create_persistent_session(user):

    if not valid_session_user(user):

        raise ValueError(
            "Invalid authenticated user."
        )

    auth_version = user.get(
        "auth_version"
    )

    if (
        type(auth_version) is not int
        or auth_version < 1
    ):

        raise SessionCreationError(
            "Credential version unavailable."
        )

    token = generate_session_token()

    session_id = create_auth_session(

        user_id=user["user_id"],

        token_hash=hash_session_token(token),

        lifetime_seconds=(
            SecurityConfig.SESSION_MAX_LIFETIME
        ),

        auth_version=auth_version
    )

    if not session_id:

        raise SessionCreationError(
            "Authentication credentials changed. "
            "Please sign in again."
        )

    return token


# Restore persistent authenticated session
def restore_persistent_session(token):

    if not valid_session_token(token):
        return None

    token_hash = hash_session_token(
        token
    )

    session = get_active_auth_session(

        token_hash=token_hash,

        idle_timeout=(
            SecurityConfig.SESSION_IDLE_TIMEOUT
        )
    )

    if not session:
        return None

    return {
        "user_id": session["user_id"],
        "full_name": session["full_name"],
        "email": session["email"]
    }


# End persistent authenticated session
def end_persistent_session(token):

    if not valid_session_token(token):
        return False

    token_hash = hash_session_token(
        token
    )

    return revoke_auth_session(
        token_hash
    )
