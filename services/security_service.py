import hashlib

from datetime import timedelta

from utils.security_config import SecurityConfig


# Generate login identity key
def generate_login_key(email):

    normalized_email = email.strip().lower()

    return hashlib.sha256(
        normalized_email.encode("utf-8")
    ).hexdigest()


# Check whether login is temporarily restricted
def is_login_locked(record, now):

    locked_until = record.get(
        "locked_until"
    )

    return (
        locked_until is not None
        and locked_until > now
    )


# Normalize expired login attempt records
def normalize_attempt_record(record, now):

    locked_until = record.get(
        "locked_until"
    )

    window_started_at = record.get(
        "window_started_at"
    )

    lock_expired = (
        locked_until is not None
        and locked_until <= now
    )

    window_expired = (

        window_started_at is None

        or now - window_started_at >= timedelta(

            seconds=(
                SecurityConfig.LOGIN_ATTEMPT_WINDOW
            )
        )
    )

    if lock_expired or window_expired:

        if not is_login_locked(record, now):

            return {
                "failed_attempts": 0,
                "window_started_at": now,
                "locked_until": None
            }

    return {
        "failed_attempts": record["failed_attempts"],
        "window_started_at": window_started_at,
        "locked_until": locked_until
    }


# Record failed authentication
def record_failed_login(record, now):

    attempt = normalize_attempt_record(
        record,
        now
    )

    if is_login_locked(attempt, now):
        return attempt

    attempt["failed_attempts"] += 1

    if (

        attempt["failed_attempts"]

        >= SecurityConfig.MAX_LOGIN_ATTEMPTS

    ):

        attempt["locked_until"] = (

            now + timedelta(

                seconds=(
                    SecurityConfig.LOGIN_LOCKOUT_DURATION
                )
            )
        )

    return attempt