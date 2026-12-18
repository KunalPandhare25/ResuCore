from contextlib import contextmanager

from database.db_connection import database_connection


# Lock login attempt record during authentication
@contextmanager
def locked_login_attempt(login_key):

    with database_connection() as connection:

        cursor = connection.cursor(
            dictionary=True
        )

        try:

            connection.start_transaction()

            cursor.execute(
                """
                INSERT INTO auth_login_attempts (
                    login_key,
                    failed_attempts,
                    window_started_at,
                    updated_at
                )
                VALUES (
                    %s,
                    0,
                    UTC_TIMESTAMP(6),
                    UTC_TIMESTAMP(6)
                )
                ON DUPLICATE KEY UPDATE
                    login_key = login_key
                """,
                (login_key,)
            )

            cursor.execute(
                """
                SELECT
                    failed_attempts,
                    window_started_at,
                    locked_until

                FROM auth_login_attempts

                WHERE login_key = %s

                FOR UPDATE
                """,
                (login_key,)
            )

            record = cursor.fetchone()

            cursor.execute(
                """
                SELECT UTC_TIMESTAMP(6) AS db_now
                """
            )

            now = cursor.fetchone()["db_now"]
            yield cursor, record, now

            connection.commit()

        except Exception:

            connection.rollback()

            raise

        finally:

            cursor.close()


# Update failed login information
def update_login_attempt(
    cursor,
    login_key,
    attempt
):

    cursor.execute(
        """
        UPDATE auth_login_attempts

        SET
            failed_attempts = %s,

            window_started_at = %s,

            locked_until = %s,

            updated_at = UTC_TIMESTAMP(6)

        WHERE login_key = %s
        """,
        (
            attempt["failed_attempts"],
            attempt["window_started_at"],
            attempt["locked_until"],
            login_key
        )
    )


# Reset login attempts after successful authentication
def reset_login_attempt(cursor, login_key):

    cursor.execute(
        """
        DELETE FROM auth_login_attempts
        WHERE login_key = %s
        """,
        (login_key,)
    )