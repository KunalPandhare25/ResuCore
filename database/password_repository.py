from datetime import timedelta

from database.db_connection import database_connection


# Create or replace a password reset token
def create_password_reset(
    email,
    token_hash,
    lifetime_seconds,
    cooldown_seconds
):

    with database_connection() as connection:

        cursor = connection.cursor(
            dictionary=True
        )

        try:

            connection.start_transaction()

            cursor.execute(
                """
                SELECT user_id, email

                FROM users

                WHERE email = %s

                FOR UPDATE
                """,
                (email,)
            )

            user = cursor.fetchone()

            if not user:

                connection.commit()

                return None

            cursor.execute(
                """
                SELECT created_at

                FROM password_reset_tokens

                WHERE user_id = %s

                FOR UPDATE
                """,
                (user["user_id"],)
            )

            previous = cursor.fetchone()

            cursor.execute(
                "SELECT UTC_TIMESTAMP(6) AS db_now"
            )

            now = cursor.fetchone()["db_now"]

            if previous:

                elapsed = (
                    now - previous["created_at"]
                ).total_seconds()

                if elapsed < cooldown_seconds:

                    connection.commit()

                    return None

            expires_at = now + timedelta(
                seconds=lifetime_seconds
            )

            cursor.execute(
                """
                INSERT INTO password_reset_tokens (
                    user_id,
                    token_hash,
                    created_at,
                    expires_at,
                    used_at
                )

                VALUES (%s, %s, %s, %s, NULL)

                ON DUPLICATE KEY UPDATE

                    token_hash = %s,

                    created_at = %s,

                    expires_at = %s,

                    used_at = NULL
                """,
                (
                    user["user_id"],
                    token_hash,
                    now,
                    expires_at,
                    token_hash,
                    now,
                    expires_at
                )
            )

            connection.commit()

            return user["email"]

        except Exception:

            connection.rollback()

            raise

        finally:

            cursor.close()


# Update password and revoke account security tokens
def update_account_password(
    cursor,
    user_id,
    email,
    password_hash
):

    cursor.execute(
        """
        UPDATE users

        SET
            password_hash = %s,

            auth_version = auth_version + 1

        WHERE user_id = %s
        """,
        (password_hash, user_id)
    )

    cursor.execute(
        """
        UPDATE password_reset_tokens

        SET used_at = UTC_TIMESTAMP(6)

        WHERE user_id = %s

          AND used_at IS NULL
        """,
        (user_id,)
    )

    cursor.execute(
        """
        UPDATE auth_sessions

        SET revoked_at = UTC_TIMESTAMP(6)

        WHERE user_id = %s

          AND revoked_at IS NULL
        """,
        (user_id,)
    )

    cursor.execute(
        """
        DELETE FROM auth_login_attempts

        WHERE login_key = SHA2(%s, 256)
        """,
        (email.strip().lower(),)
    )


# Consume reset token and update password
def consume_password_reset(
    token_hash,
    password_hash
):

    with database_connection() as connection:

        cursor = connection.cursor(
            dictionary=True
        )

        try:

            connection.start_transaction()

            cursor.execute(
                """
                SELECT user_id

                FROM password_reset_tokens

                WHERE token_hash = %s
                """,
                (token_hash,)
            )

            token_record = cursor.fetchone()

            if not token_record:

                connection.rollback()

                return False

            user_id = token_record["user_id"]

            cursor.execute(
                """
                SELECT user_id, email

                FROM users

                WHERE user_id = %s

                FOR UPDATE
                """,
                (user_id,)
            )

            user = cursor.fetchone()

            if not user:

                connection.rollback()

                return False

            cursor.execute(
                """
                SELECT user_id

                FROM password_reset_tokens

                WHERE user_id = %s

                  AND token_hash = %s

                  AND used_at IS NULL

                  AND expires_at > UTC_TIMESTAMP(6)

                FOR UPDATE
                """,
                (user_id, token_hash)
            )

            if not cursor.fetchone():

                connection.rollback()

                return False

            update_account_password(

                cursor,

                user_id,

                user["email"],

                password_hash
            )

            connection.commit()

            return True

        except Exception:

            connection.rollback()

            raise

        finally:

            cursor.close()


# Change password using an active authenticated session
def change_account_password(
    session_token_hash,
    current_password,
    new_password_hash,
    verify_password,
    idle_timeout
):

    with database_connection() as connection:

        cursor = connection.cursor(
            dictionary=True
        )

        try:

            connection.start_transaction()

            cursor.execute(
                """
                SELECT user_id

                FROM auth_sessions

                WHERE token_hash = %s
                """,
                (session_token_hash,)
            )

            session = cursor.fetchone()

            if not session:

                connection.rollback()

                return False

            user_id = session["user_id"]

            cursor.execute(
                """
                SELECT user_id, email, password_hash

                FROM users

                WHERE user_id = %s

                FOR UPDATE
                """,
                (user_id,)
            )

            user = cursor.fetchone()

            if not user:

                connection.rollback()

                return False

            cursor.execute(
                """
                SELECT session_id

                FROM auth_sessions

                WHERE token_hash = %s

                  AND user_id = %s

                  AND revoked_at IS NULL

                  AND expires_at > UTC_TIMESTAMP(6)

                  AND last_activity_at > DATE_SUB(
                      UTC_TIMESTAMP(6),
                      INTERVAL %s SECOND
                  )

                FOR UPDATE
                """,
                (
                    session_token_hash,
                    user_id,
                    idle_timeout
                )
            )

            if not cursor.fetchone():

                connection.rollback()

                return False

            if not verify_password(
                current_password,
                user["password_hash"]
            ):

                connection.rollback()

                return False

            update_account_password(

                cursor,

                user_id,

                user["email"],

                new_password_hash
            )

            connection.commit()

            return True

        except Exception:

            connection.rollback()

            raise

        finally:

            cursor.close()