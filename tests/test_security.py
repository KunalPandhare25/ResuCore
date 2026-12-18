from datetime import datetime, timedelta

import pytest

from services.security_service import (
    generate_login_key,
    is_login_locked,
    normalize_attempt_record,
    record_failed_login
)

from utils.security_config import SecurityConfig


@pytest.fixture
def now():

    return datetime(
        2026, 12, 18, 10, 0, 0
    )


@pytest.fixture
def record(now):

    return {
        "failed_attempts": 0,
        "window_started_at": now,
        "locked_until": None
    }


def test_generate_login_key():

    result = generate_login_key(
        "test@example.com"
    )

    assert len(result) == 64


def test_normalized_login_key():

    assert generate_login_key(
        " TEST@example.com "
    ) == generate_login_key(
        "test@example.com"
    )


def test_different_login_keys():

    assert generate_login_key(
        "first@example.com"
    ) != generate_login_key(
        "second@example.com"
    )


def test_new_record_not_locked(record, now):

    assert is_login_locked(
        record,
        now
    ) is False


def test_first_failed_attempt(record, now):

    result = record_failed_login(
        record,
        now
    )

    assert result["failed_attempts"] == 1

    assert result["locked_until"] is None


def test_maximum_login_attempts(record, now):

    for _ in range(
        SecurityConfig.MAX_LOGIN_ATTEMPTS
    ):

        record = record_failed_login(
            record,
            now
        )

    assert is_login_locked(
        record,
        now
    ) is True


def test_lockout_duration(record, now):

    record["failed_attempts"] = (
        SecurityConfig.MAX_LOGIN_ATTEMPTS - 1
    )

    result = record_failed_login(
        record,
        now
    )

    assert result["locked_until"] == (

        now + timedelta(

            seconds=(
                SecurityConfig.LOGIN_LOCKOUT_DURATION
            )
        )
    )


def test_expired_lockout(record, now):

    record["locked_until"] = (
        now - timedelta(seconds=1)
    )

    assert is_login_locked(
        record,
        now
    ) is False


def test_expired_attempt_window(record, now):

    record["failed_attempts"] = 3

    record["window_started_at"] = (

        now - timedelta(

            seconds=(
                SecurityConfig.LOGIN_ATTEMPT_WINDOW
            )
        )
    )

    result = normalize_attempt_record(
        record,
        now
    )

    assert result["failed_attempts"] == 0


def test_reset_after_expired_lock(record, now):

    record["failed_attempts"] = 5

    record["locked_until"] = (
        now - timedelta(seconds=1)
    )

    result = normalize_attempt_record(
        record,
        now
    )

    assert result["failed_attempts"] == 0

    assert result["locked_until"] is None


def test_active_lock_not_extended(record, now):

    locked_until = now + timedelta(
        minutes=5
    )

    record["failed_attempts"] = 5

    record["locked_until"] = locked_until

    result = record_failed_login(
        record,
        now
    )

    assert result["locked_until"] == locked_until

    assert result["failed_attempts"] == 5


def test_active_lock_survives_window_expiration(
    record,
    now
):

    record["failed_attempts"] = 5

    record["window_started_at"] = (
        now - timedelta(hours=1)
    )

    record["locked_until"] = (
        now + timedelta(minutes=5)
    )

    result = normalize_attempt_record(
        record,
        now
    )

    assert is_login_locked(
        result,
        now
    ) is True