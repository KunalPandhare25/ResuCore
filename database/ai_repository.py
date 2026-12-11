import json

from database.db_connection import get_connection


# Reserve one daily AI request
def reserve_ai_request(
    user_id,
    task,
    model,
    daily_limit
):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO ai_daily_usage (
                user_id,
                usage_date,
                request_count
            )

            VALUES (%s, UTC_DATE(), 0)

            ON DUPLICATE KEY UPDATE
                request_count = request_count
        """, (user_id,))

        cursor.execute("""
            UPDATE ai_daily_usage

            SET request_count = request_count + 1

            WHERE user_id = %s
              AND usage_date = UTC_DATE()
              AND request_count < %s
        """, (
            user_id,
            daily_limit
        ))

        if cursor.rowcount != 1:

            connection.rollback()

            return None

        cursor.execute("""
            INSERT INTO ai_requests (
                user_id,
                task,
                model,
                status
            )

            VALUES (%s, %s, %s, 'pending')
        """, (
            user_id,
            task,
            model
        ))

        request_id = cursor.lastrowid

        connection.commit()

        return request_id

    except Exception:

        connection.rollback()

        raise

    finally:

        connection.close()


# Complete AI request metadata
def complete_ai_request(
    user_id,
    request_id,
    status,
    usage,
    error_type=None
):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            UPDATE ai_requests

            SET
                status = %s,
                input_tokens = %s,
                output_tokens = %s,
                thinking_tokens = %s,
                total_tokens = %s,
                error_type = %s,
                completed_at = CURRENT_TIMESTAMP

            WHERE request_id = %s
              AND user_id = %s
              AND status = 'pending'
        """, (
            status,
            usage.get("input_tokens"),
            usage.get("output_tokens"),
            usage.get("thinking_tokens"),
            usage.get("total_tokens"),
            error_type,
            request_id,
            user_id
        ))

        updated = cursor.rowcount == 1

        connection.commit()

        return updated

    except Exception:

        connection.rollback()

        raise

    finally:

        connection.close()


# Retrieve AI usage statistics
def get_ai_usage_statistics(user_id):

    connection = get_connection()

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        cursor.execute("""
            SELECT request_count

            FROM ai_daily_usage

            WHERE user_id = %s
              AND usage_date = UTC_DATE()
        """, (user_id,))

        daily = cursor.fetchone()

        cursor.execute("""
            SELECT

                COUNT(*) AS total_requests,

                COUNT(
                    CASE WHEN status = 'success'
                    THEN 1 END
                ) AS successful_requests,

                COUNT(
                    CASE WHEN status = 'failed'
                    THEN 1 END
                ) AS failed_requests,

                COUNT(
                    CASE WHEN status = 'pending'
                    THEN 1 END
                ) AS pending_requests,

                SUM(total_tokens)
                    AS total_tokens,

                COUNT(total_tokens)
                    AS measured_requests

            FROM ai_requests

            WHERE user_id = %s
        """, (user_id,))

        stats = cursor.fetchone()

        stats["daily_requests"] = (
            daily["request_count"]
            if daily else 0
        )

        if stats["total_tokens"] is not None:

            stats["total_tokens"] = int(
                stats["total_tokens"]
            )

        cursor.execute("""
            SELECT COUNT(*) AS saved_generations

            FROM ai_generations

            WHERE user_id = %s
        """, (user_id,))

        stats.update(
            cursor.fetchone()
        )

        return stats

    finally:

        connection.close()


# Save successful AI generation
def save_ai_generation(
    user_id,
    request_id,
    title,
    result
):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        report = json.dumps(
            result,
            ensure_ascii=False,
            allow_nan=False
        )

        cursor.execute("""
            INSERT INTO ai_generations (
                user_id,
                request_id,
                title,
                result_json
            )

            SELECT
                user_id,
                request_id,
                %s,
                %s

            FROM ai_requests

            WHERE request_id = %s
              AND user_id = %s
              AND status = 'success'

            ON DUPLICATE KEY UPDATE

                generation_id = LAST_INSERT_ID(
                    generation_id
                ),

                title = %s,

                result_json = %s,

                updated_at = CURRENT_TIMESTAMP
        """, (
            title,
            report,
            request_id,
            user_id,
            title,
            report
        ))

        generation_id = cursor.lastrowid

        if not generation_id:

            connection.rollback()

            return None

        connection.commit()

        return generation_id

    except Exception:

        connection.rollback()

        raise

    finally:

        connection.close()


# Retrieve saved generations
def get_ai_generations(user_id):

    connection = get_connection()

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        cursor.execute("""
            SELECT

                g.generation_id,
                g.title,
                g.created_at,
                g.updated_at,
                r.task,
                r.model,
                r.total_tokens

            FROM ai_generations g

            INNER JOIN ai_requests r

                ON g.request_id = r.request_id

                AND g.user_id = r.user_id

            WHERE g.user_id = %s

            ORDER BY
                g.updated_at DESC,
                g.generation_id DESC
        """, (user_id,))

        return cursor.fetchall()

    finally:

        connection.close()


# Retrieve individual saved generation
def get_ai_generation(
    user_id,
    generation_id
):

    connection = get_connection()

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        cursor.execute("""
            SELECT

                g.*,
                r.task,
                r.model

            FROM ai_generations g

            INNER JOIN ai_requests r

                ON g.request_id = r.request_id

                AND g.user_id = r.user_id

            WHERE g.user_id = %s
              AND g.generation_id = %s
        """, (
            user_id,
            generation_id
        ))

        record = cursor.fetchone()

        if record and isinstance(
            record["result_json"], str
        ):

            record["result_json"] = json.loads(
                record["result_json"]
            )

        return record

    finally:

        connection.close()


# Delete owned AI generation
def delete_ai_generation(
    user_id,
    generation_id
):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM ai_generations

            WHERE user_id = %s
              AND generation_id = %s
        """, (
            user_id,
            generation_id
        ))

        deleted = cursor.rowcount == 1

        connection.commit()

        return deleted

    except Exception:

        connection.rollback()

        raise

    finally:

        connection.close()