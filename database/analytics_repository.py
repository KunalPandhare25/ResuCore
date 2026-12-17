from database.db_connection import get_connection


# Retrieve unified dashboard information
def get_analytics_data(user_id):

    connection = get_connection()

    cursor = None

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        query = """
            SELECT

                (
                    SELECT COUNT(*)
                    FROM resume_analyses
                    WHERE user_id = %s
                ) AS resume_count,

                (
                    SELECT COUNT(*)
                    FROM job_matches jm
                    INNER JOIN resume_analyses ra
                        ON jm.analysis_id = ra.analysis_id
                    WHERE ra.user_id = %s
                ) AS job_match_count,

                (
                    SELECT COUNT(*)
                    FROM ai_generations
                    WHERE user_id = %s
                ) AS ai_result_count,

                (
                    SELECT COUNT(*)
                    FROM career_reports
                    WHERE user_id = %s
                ) AS career_report_count,

                (
                    SELECT COUNT(*)
                    FROM interview_sessions
                    WHERE user_id = %s
                ) AS interview_count,

                (
                    SELECT COUNT(*)
                    FROM interview_sessions
                    WHERE user_id = %s
                      AND status = 'completed'
                ) AS completed_interviews,

                (
                    SELECT COUNT(*)
                    FROM interview_sessions
                    WHERE user_id = %s
                      AND status = 'completed'
                      AND evaluated_count = question_count
                      AND question_count > 0
                ) AS fully_evaluated_interviews,

                (
                    SELECT COALESCE(
                        SUM(evaluated_count), 0
                    )
                    FROM interview_sessions
                    WHERE user_id = %s
                ) AS evaluated_answers
        """

        cursor.execute(

            query,

            (user_id,) * 8
        )

        counts = cursor.fetchone()

        latest_resume_query = """
            SELECT

                analysis_id,
                file_name,
                total_skills,
                profile_coverage,
                updated_at

            FROM resume_analyses

            WHERE user_id = %s

            ORDER BY updated_at DESC,
                     analysis_id DESC

            LIMIT 1
        """

        cursor.execute(

            latest_resume_query,

            (user_id,)
        )

        latest_resume = cursor.fetchone()

        return {

            "counts": counts,

            "latest_resume": latest_resume
        }

    finally:

        if cursor is not None:
            cursor.close()

        connection.close()