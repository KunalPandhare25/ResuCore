from database.db_connection import get_connection


# Supported analytics sources
ACTIVITY_SOURCES = {

    "Resume analyses": "resume_analyses",

    "Job matches": "job_matches",

    "AI results": "ai_generations",

    "Career reports": "career_reports",

    "Mock interviews": "interview_sessions"
}


# Retrieve career activity and interview trends
def get_trend_data(
    user_id,
    start_date,
    end_date
):

    connection = get_connection()

    cursor = None

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        cursor.execute(
            "SET time_zone = '+00:00'"
        )

        queries = []

        parameters = []

        for label, table in ACTIVITY_SOURCES.items():

            # Job matches inherit ownership from resumes
            if table == "job_matches":

                source = """
                    job_matches src

                    INNER JOIN resume_analyses ra

                        ON src.analysis_id = ra.analysis_id
                """

                owner_column = "ra.user_id"

            else:

                source = f"{table} src"

                owner_column = "src.user_id"

            queries.append(f"""
                SELECT

                    %s AS activity_type,

                    DATE(src.created_at) AS activity_date,

                    COUNT(*) AS total

                FROM {source}

                WHERE {owner_column} = %s

                  AND src.created_at >= %s

                  AND src.created_at < %s

                GROUP BY DATE(src.created_at)
            """)

            parameters.extend([

                label,

                user_id,

                start_date,

                end_date
            ])

        activity_query = " UNION ALL ".join(
            queries
        )

        cursor.execute(

            activity_query,

            tuple(parameters)
        )

        activity = cursor.fetchall()

        # Retrieve comparable interview attempts
        interview_query = """
            SELECT

                history_id,

                target_role,

                interview_type,

                difficulty,

                question_count,

                evaluated_count,

                average_score,

                status,

                completed_at

            FROM interview_sessions

            WHERE user_id = %s

              AND completed_at >= %s

              AND completed_at < %s

              AND status = 'completed'

              AND evaluated_count = question_count

              AND question_count > 0

              AND average_score IS NOT NULL

            ORDER BY completed_at ASC,
                     history_id ASC
        """

        cursor.execute(

            interview_query,

            (
                user_id,
                start_date,
                end_date
            )
        )

        interviews = cursor.fetchall()

        return {

            "activity": activity,

            "interviews": interviews
        }

    finally:

        if cursor is not None:
            cursor.close()

        connection.close()