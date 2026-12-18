import json

from database.db_connection import get_connection


# Save or update an interview attempt
def save_interview_session(user_id, data):

    connection = get_connection()

    cursor = None

    try:

        cursor = connection.cursor()

        query = """
            INSERT INTO interview_sessions (

                user_id,
                session_id,
                target_role,
                interview_type,
                difficulty,
                status,
                question_count,
                answered_count,
                skipped_count,
                evaluated_count,
                average_score,
                evaluation_coverage,
                duration_seconds,
                snapshot_json,
                completed_at

            )

            VALUES (

                %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s

            )

            ON DUPLICATE KEY UPDATE

                history_id = LAST_INSERT_ID(history_id),

                answered_count = %s,

                skipped_count = %s,

                evaluated_count = %s,

                average_score = %s,

                evaluation_coverage = %s,

                duration_seconds = %s,

                snapshot_json = %s,

                updated_at = CURRENT_TIMESTAMP
        """

        snapshot_json = json.dumps(

            data["snapshot"],

            ensure_ascii=False,

            allow_nan=False
        )

        values = (

            user_id,

            data["session_id"],

            data["target_role"],

            data["interview_type"],

            data["difficulty"],

            data["status"],

            data["question_count"],

            data["answered_count"],

            data["skipped_count"],

            data["evaluated_count"],

            data["average_score"],

            data["evaluation_coverage"],

            data["duration_seconds"],

            snapshot_json,

            data["completed_at"],

            data["answered_count"],

            data["skipped_count"],

            data["evaluated_count"],

            data["average_score"],

            data["evaluation_coverage"],

            data["duration_seconds"],

            snapshot_json
        )

        cursor.execute(query, values)

        history_id = cursor.lastrowid

        connection.commit()

        return history_id

    except Exception:

        connection.rollback()

        raise

    finally:

        try:

            if cursor is not None:
                cursor.close()

        finally:

            connection.close()


# Retrieve interview history
def get_interview_history(user_id):

    connection = get_connection()

    cursor = None

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        query = """
            SELECT

                history_id,
                session_id,
                target_role,
                interview_type,
                difficulty,
                status,
                question_count,
                answered_count,
                skipped_count,
                evaluated_count,
                average_score,
                evaluation_coverage,
                duration_seconds,
                completed_at,
                updated_at

            FROM interview_sessions

            WHERE user_id = %s

            ORDER BY completed_at DESC,
                     history_id DESC

            LIMIT 100
        """

        cursor.execute(
            query,
            (user_id,)
        )

        return cursor.fetchall()

    finally:

        try:

            if cursor is not None:
                cursor.close()

        finally:

            connection.close()


# Retrieve a specific interview
def get_saved_interview(user_id, history_id):

    connection = get_connection()

    cursor = None

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        query = """
            SELECT *

            FROM interview_sessions

            WHERE user_id = %s

              AND history_id = %s
        """

        cursor.execute(

            query,

            (user_id, history_id)
        )

        record = cursor.fetchone()

        if not record:
            return None

        if isinstance(
            record["snapshot_json"],
            (str, bytes)
        ):

            record["snapshot_json"] = json.loads(
                record["snapshot_json"]
            )

        return record

    finally:

        try:

            if cursor is not None:
                cursor.close()

        finally:

            connection.close()


# Delete a user-owned interview
def delete_interview_session(
    user_id,
    history_id
):

    connection = get_connection()

    cursor = None

    try:

        cursor = connection.cursor()

        query = """
            DELETE FROM interview_sessions

            WHERE user_id = %s

              AND history_id = %s
        """

        cursor.execute(

            query,

            (user_id, history_id)
        )

        deleted = cursor.rowcount > 0

        connection.commit()

        return deleted

    except Exception:

        connection.rollback()

        raise

    finally:

        try:

            if cursor is not None:
                cursor.close()

        finally:

            connection.close()
