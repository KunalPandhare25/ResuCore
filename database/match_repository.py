
import json

from database.db_connection import get_connection


# Save an owned job comparison
def save_job_match(user_id, data):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        query = """
            INSERT INTO job_matches (
                analysis_id,
                job_title,
                company,
                job_description,
                job_hash,
                keyword_score,
                lexical_score,
                semantic_score,
                compatibility_score,
                evaluation_type,
                match_json
            )

            SELECT
                analysis_id,
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s

            FROM resume_analyses

            WHERE analysis_id = %s
              AND user_id = %s

            ON DUPLICATE KEY UPDATE

                match_id = LAST_INSERT_ID(
                    match_id
                ),

                job_title = %s,
                company = %s,
                job_description = %s,
                keyword_score = %s,
                lexical_score = %s,
                semantic_score = %s,
                compatibility_score = %s,
                evaluation_type = %s,
                match_json = %s,
                updated_at = CURRENT_TIMESTAMP
        """

        report_json = json.dumps(
            data["result"],
            ensure_ascii=False,
            allow_nan=False
        )

        values = (
            data["job_title"],
            data["company"],
            data["job_description"],
            data["job_hash"],
            data["keyword_score"],
            data["lexical_score"],
            data["semantic_score"],
            data["compatibility_score"],
            data["evaluation_type"],
            report_json,

            data["analysis_id"],
            user_id,

            data["job_title"],
            data["company"],
            data["job_description"],
            data["keyword_score"],
            data["lexical_score"],
            data["semantic_score"],
            data["compatibility_score"],
            data["evaluation_type"],
            report_json
        )

        cursor.execute(query, values)

        match_id = cursor.lastrowid

        if not match_id:

            connection.rollback()

            return None

        connection.commit()

        return match_id

    except Exception:

        connection.rollback()

        raise

    finally:

        connection.close()


# Retrieve owned match history
def get_job_matches(user_id):

    connection = get_connection()

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        cursor.execute("""
            SELECT
                m.match_id,
                m.analysis_id,
                m.job_title,
                m.company,
                m.keyword_score,
                m.lexical_score,
                m.semantic_score,
                m.compatibility_score,
                m.evaluation_type,
                m.created_at,
                m.updated_at,
                r.file_name

            FROM job_matches m

            INNER JOIN resume_analyses r
                ON m.analysis_id = r.analysis_id

            WHERE r.user_id = %s

            ORDER BY
                m.updated_at DESC,
                m.match_id DESC
        """, (user_id,))

        return cursor.fetchall()

    finally:

        connection.close()


# Retrieve individual owned comparison
def get_job_match(user_id, match_id):

    connection = get_connection()

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        cursor.execute("""
            SELECT
                m.*,
                r.file_name

            FROM job_matches m

            INNER JOIN resume_analyses r
                ON m.analysis_id = r.analysis_id

            WHERE m.match_id = %s
              AND r.user_id = %s
        """, (
            match_id,
            user_id
        ))

        record = cursor.fetchone()

        if record and isinstance(
            record["match_json"], str
        ):

            record["match_json"] = json.loads(
                record["match_json"]
            )

        return record

    finally:

        connection.close()


# Delete an owned comparison
def delete_job_match(user_id, match_id):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            DELETE m

            FROM job_matches m

            INNER JOIN resume_analyses r
                ON m.analysis_id = r.analysis_id

            WHERE m.match_id = %s
              AND r.user_id = %s
        """, (
            match_id,
            user_id
        ))

        deleted = cursor.rowcount > 0

        connection.commit()

        return deleted

    except Exception:

        connection.rollback()

        raise

    finally:

        connection.close()


# Retrieve match dashboard statistics
def get_job_match_statistics(user_id):

    connection = get_connection()

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        cursor.execute("""
            SELECT
                COUNT(*) AS total_matches,

                MAX(
                    CASE
                        WHEN m.evaluation_type = 'full'
                        THEN m.compatibility_score
                    END
                ) AS best_full_score,

                COUNT(
                    CASE
                        WHEN m.evaluation_type = 'full'
                        THEN 1
                    END
                ) AS full_matches

            FROM job_matches m

            INNER JOIN resume_analyses r
                ON m.analysis_id = r.analysis_id

            WHERE r.user_id = %s
        """, (user_id,))

        statistics = cursor.fetchone()

        cursor.execute("""
            SELECT
                m.job_title,
                m.company,
                m.compatibility_score,
                m.evaluation_type,
                m.updated_at

            FROM job_matches m

            INNER JOIN resume_analyses r
                ON m.analysis_id = r.analysis_id

            WHERE r.user_id = %s

            ORDER BY
                m.updated_at DESC,
                m.match_id DESC

            LIMIT 1
        """, (user_id,))

        statistics["latest_match"] = (
            cursor.fetchone()
        )

        return statistics

    finally:

        connection.close()
