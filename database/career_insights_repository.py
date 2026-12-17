from database.db_connection import get_connection


# Retrieve recent career intelligence
def get_career_insight_data(user_id):

    connection = get_connection()

    cursor = None

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        # Retrieve latest job comparison
        cursor.execute(
            """
            SELECT

                jm.job_title,

                jm.compatibility_score,

                jm.evaluation_type

            FROM job_matches jm

            INNER JOIN resume_analyses ra

                ON jm.analysis_id = ra.analysis_id

            WHERE ra.user_id = %s

            ORDER BY jm.updated_at DESC,
                     jm.match_id DESC

            LIMIT 1
            """,

            (user_id,)
        )

        latest_job_match = cursor.fetchone()

        # Retrieve latest career report
        cursor.execute(
            """
            SELECT

                report_type,

                target_role,

                evaluation_type

            FROM career_reports

            WHERE user_id = %s

            ORDER BY updated_at DESC,
                     report_id DESC

            LIMIT 1
            """,

            (user_id,)
        )

        latest_career_report = cursor.fetchone()

        # Retrieve latest interview
        cursor.execute(
            """
            SELECT

                target_role,

                interview_type,

                difficulty,

                status,

                question_count,

                evaluated_count,

                average_score

            FROM interview_sessions

            WHERE user_id = %s

            ORDER BY completed_at DESC,
                     history_id DESC

            LIMIT 1
            """,

            (user_id,)
        )

        latest_interview = cursor.fetchone()

        return {

            "latest_job_match": latest_job_match,

            "latest_career_report": latest_career_report,

            "latest_interview": latest_interview
        }

    finally:

        if cursor is not None:
            cursor.close()

        connection.close()