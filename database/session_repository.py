from database.db_connection import database_connection


# Store authenticated session with credential validation
def create_auth_session(
    user_id,
    token_hash,
    lifetime_seconds,
    auth_version
):

    with database_connection() as connection:

        cursor = connection.cursor(
            dictionary=True
        )

        try:

            connection.start_transaction()

            cursor.execute(
                """
                SELECT auth_version
                FROM users
                WHERE user_id = %s
                FOR UPDATE
                """,
                (user_id,)
            )

            user = cursor.fetchone()

            # Reject outdated authentication credentials
            if (
                not user
                or user["auth_version"] != auth_version
            ):

                connection.rollback()

                return None

            query = """
                INSERT INTO auth_sessions (
                    user_id,
                    token_hash,
                    created_at,
                    last_activity_at,
                    expires_at
                )
                VALUES (
                    %s,
                    %s,
                    UTC_TIMESTAMP(6),
                    UTC_TIMESTAMP(6),
                    DATE_ADD(
                        UTC_TIMESTAMP(6),
                        INTERVAL %s SECOND
                    )
                )
            """

            cursor.execute(
                query,
                (
                    user_id,
                    token_hash,
                    lifetime_seconds
                )
            )

            session_id = cursor.lastrowid

            connection.commit()

            return session_id

        except Exception:

            connection.rollback()

            raise

        finally:

            cursor.close()


# Validate and refresh an existing session
def get_active_auth_session(
    token_hash,
    idle_timeout
):

    with database_connection() as connection:

        cursor = connection.cursor(
            dictionary=True
        )

        try:

            connection.start_transaction()

            query = """
                SELECT
                    s.session_id,
                    s.user_id,
                    u.full_name,
                    u.email

                FROM auth_sessions AS s

                INNER JOIN users AS u
                    ON s.user_id = u.user_id

                WHERE s.token_hash = %s

                  AND s.revoked_at IS NULL

                  AND s.expires_at > UTC_TIMESTAMP(6)

                  AND s.last_activity_at > DATE_SUB(
                      UTC_TIMESTAMP(6),
                      INTERVAL %s SECOND
                  )

                FOR UPDATE
            """

            cursor.execute(
                query,
                (
                    token_hash,
                    idle_timeout
                )
            )

            session = cursor.fetchone()

            if not session:

                connection.commit()

                return None

            update_query = """
                UPDATE auth_sessions

                SET last_activity_at = UTC_TIMESTAMP(6)

                WHERE session_id = %s
            """

            cursor.execute(
                update_query,
                (session["session_id"],)
            )

            connection.commit()

            return session

        except Exception:

            connection.rollback()

            raise

        finally:

            cursor.close()


# Revoke an authenticated session
def revoke_auth_session(token_hash):

    with database_connection() as connection:

        cursor = connection.cursor()

        try:

            query = """
                UPDATE auth_sessions

                SET revoked_at = UTC_TIMESTAMP(6)

                WHERE token_hash = %s

                  AND revoked_at IS NULL
            """

            cursor.execute(
                query,
                (token_hash,)
            )

            revoked = cursor.rowcount > 0

            connection.commit()

            return revoked

        except Exception:

            connection.rollback()

            raise

        finally:

            cursor.close()