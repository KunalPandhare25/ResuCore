
import json

from database.db_connection import get_connection


# Save or update resume analysis
def save_resume_analysis(user_id, data):

    connection = get_connection()
    cursor = None

    try:

        cursor = connection.cursor()

        query = """
            INSERT INTO resume_analyses (
                user_id,
                file_name,
                file_type,
                file_hash,
                file_size,
                word_count,
                total_skills,
                profile_coverage,
                extracted_text,
                analysis_json
            )
            VALUES (
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s
            )
            ON DUPLICATE KEY UPDATE
                analysis_id = LAST_INSERT_ID(analysis_id),
                file_name = %s,
                file_type = %s,
                file_size = %s,
                word_count = %s,
                total_skills = %s,
                profile_coverage = %s,
                extracted_text = %s,
                analysis_json = %s,
                updated_at = CURRENT_TIMESTAMP
        """

        analysis_json = json.dumps(
            data["analysis"],
            ensure_ascii=False
        )

        values = (
            user_id,
            data["file_name"],
            data["file_type"],
            data["file_hash"],
            data["file_size"],
            data["word_count"],
            data["total_skills"],
            data["profile_coverage"],
            data["extracted_text"],
            analysis_json,
            data["file_name"],
            data["file_type"],
            data["file_size"],
            data["word_count"],
            data["total_skills"],
            data["profile_coverage"],
            data["extracted_text"],
            analysis_json
        )

        cursor.execute(query, values)

        analysis_id = cursor.lastrowid

        connection.commit()

        return analysis_id

    except Exception:

        connection.rollback()
        raise

    finally:

        if cursor is not None:
            cursor.close()

        connection.close()


# Retrieve resume history for a user
def get_resume_history(user_id):

    connection = get_connection()
    cursor = None

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        query = """
            SELECT
                analysis_id,
                file_name,
                file_type,
                file_size,
                word_count,
                total_skills,
                profile_coverage,
                created_at,
                updated_at
            FROM resume_analyses
            WHERE user_id = %s
            ORDER BY updated_at DESC,
                     analysis_id DESC
        """

        cursor.execute(
            query,
            (user_id,)
        )

        return cursor.fetchall()

    finally:

        if cursor is not None:
            cursor.close()

        connection.close()


# Retrieve a specific saved analysis
def get_resume_analysis(user_id, analysis_id):

    connection = get_connection()
    cursor = None

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        query = """
            SELECT
                analysis_id,
                file_name,
                file_type,
                word_count,
                total_skills,
                profile_coverage,
                extracted_text,
                analysis_json,
                created_at,
                updated_at
            FROM resume_analyses
            WHERE analysis_id = %s
              AND user_id = %s
        """

        cursor.execute(
            query,
            (analysis_id, user_id)
        )

        record = cursor.fetchone()

        if not record:
            return None

        if isinstance(record["analysis_json"], str):

            record["analysis_json"] = json.loads(
                record["analysis_json"]
            )

        return record

    finally:

        if cursor is not None:
            cursor.close()

        connection.close()


# Delete a user-owned resume analysis
def delete_resume_analysis(user_id, analysis_id):

    connection = get_connection()
    cursor = None

    try:

        cursor = connection.cursor()

        query = """
            DELETE FROM resume_analyses
            WHERE analysis_id = %s
              AND user_id = %s
        """

        cursor.execute(
            query,
            (analysis_id, user_id)
        )

        deleted = cursor.rowcount > 0

        connection.commit()

        return deleted

    except Exception:

        connection.rollback()
        raise

    finally:

        if cursor is not None:
            cursor.close()

        connection.close()


# Retrieve dashboard statistics
def get_resume_statistics(user_id):

    connection = get_connection()
    cursor = None

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        count_query = """
            SELECT COUNT(*) AS total_resumes
            FROM resume_analyses
            WHERE user_id = %s
        """

        cursor.execute(
            count_query,
            (user_id,)
        )

        count_result = cursor.fetchone()

        latest_query = """
            SELECT
                total_skills,
                profile_coverage,
                file_name,
                updated_at
            FROM resume_analyses
            WHERE user_id = %s
            ORDER BY updated_at DESC,
                     analysis_id DESC
            LIMIT 1
        """

        cursor.execute(
            latest_query,
            (user_id,)
        )

        latest = cursor.fetchone()

        return {
            "total_resumes": count_result["total_resumes"],
            "latest_skills": (
                latest["total_skills"]
                if latest else 0
            ),
            "latest_coverage": (
                float(latest["profile_coverage"])
                if latest else 0
            ),
            "latest_resume": (
                latest["file_name"]
                if latest else None
            ),
            "latest_analysis_at": (
                latest["updated_at"]
                if latest else None
            )
        }

    finally:

        if cursor is not None:
            cursor.close()

        connection.close()

# Retrieve latest saved ATS score
def get_latest_ats_score(user_id):

    connection = get_connection()

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        cursor.execute("""
            SELECT
                analysis_id,
                file_name,

                CAST(
                    JSON_UNQUOTE(
                        JSON_EXTRACT(
                            analysis_json,
                            '$.ats_analysis.score'
                        )
                    ) AS DECIMAL(5,2)
                ) AS ats_score

            FROM resume_analyses

            WHERE user_id = %s

              AND JSON_UNQUOTE(
                  JSON_EXTRACT(
                      analysis_json,
                      '$.ats_analysis.success'
                  )
              ) = 'true'

            ORDER BY
                updated_at DESC,
                analysis_id DESC

            LIMIT 1
        """, (user_id,))

        return cursor.fetchone()

    finally:

        connection.close()