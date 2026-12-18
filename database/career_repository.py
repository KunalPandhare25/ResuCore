import json

from database.db_connection import get_connection


# Save a career report snapshot
def insert_career_report(
    user_id,
    report_type,
    title,
    target_role,
    score,
    evaluation_type,
    report
):

    connection = get_connection()
    cursor = None

    try:

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO career_reports (

                user_id,
                report_type,
                title,
                target_role,
                score,
                evaluation_type,
                report_json

            )

            VALUES (%s, %s, %s, %s, %s, %s, %s)

        """, (

            user_id,
            report_type,
            title,
            target_role,
            score,
            evaluation_type,

            json.dumps(
                report,
                ensure_ascii=False,
                allow_nan=False
            )
        ))

        report_id = cursor.lastrowid

        connection.commit()

        return report_id

    except Exception:

        connection.rollback()

        raise

    finally:

        try:

            if cursor is not None:
                cursor.close()

        finally:

            connection.close()


# Retrieve owned career reports
def get_career_reports(user_id):

    connection = get_connection()
    cursor = None

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        cursor.execute("""
            SELECT

                report_id,
                report_type,
                title,
                target_role,
                score,
                evaluation_type,
                created_at,
                updated_at

            FROM career_reports

            WHERE user_id = %s

            ORDER BY
                created_at DESC,
                report_id DESC

        """, (user_id,))

        return cursor.fetchall()

    finally:

        try:

            if cursor is not None:
                cursor.close()

        finally:

            connection.close()


# Retrieve one owned career report
def get_career_report(user_id, report_id):

    connection = get_connection()
    cursor = None

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        cursor.execute("""
            SELECT

                report_id,
                user_id,
                report_type,
                title,
                target_role,
                score,
                evaluation_type,
                report_json,
                created_at,
                updated_at

            FROM career_reports

            WHERE user_id = %s
              AND report_id = %s

        """, (
            user_id,
            report_id
        ))

        record = cursor.fetchone()

        if record and isinstance(
            record["report_json"],
            str
        ):

            record["report_json"] = json.loads(
                record["report_json"]
            )

        return record

    finally:

        try:

            if cursor is not None:
                cursor.close()

        finally:

            connection.close()


# Delete an owned career report
def delete_career_report(
    user_id,
    report_id
):

    connection = get_connection()
    cursor = None

    try:

        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM career_reports

            WHERE user_id = %s
              AND report_id = %s

        """, (
            user_id,
            report_id
        ))

        deleted = cursor.rowcount == 1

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


# Retrieve roadmap progress
def get_roadmap_progress(
    user_id,
    report_id
):

    connection = get_connection()
    cursor = None

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        cursor.execute("""
            SELECT

                p.week_number,
                p.completed,
                p.completed_at

            FROM career_roadmap_progress p

            INNER JOIN career_reports r

                ON p.report_id = r.report_id

                AND p.user_id = r.user_id

            WHERE p.user_id = %s
              AND p.report_id = %s
              AND r.report_type = 'learning_roadmap'

            ORDER BY p.week_number

        """, (
            user_id,
            report_id
        ))

        return cursor.fetchall()

    finally:

        try:

            if cursor is not None:
                cursor.close()

        finally:

            connection.close()


# Update one weekly milestone
def update_roadmap_week(
    user_id,
    report_id,
    week_number,
    completed
):

    connection = get_connection()
    cursor = None

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        cursor.execute("""
            SELECT report_json

            FROM career_reports

            WHERE user_id = %s
              AND report_id = %s
              AND report_type = 'learning_roadmap'

            FOR UPDATE

        """, (
            user_id,
            report_id
        ))

        record = cursor.fetchone()

        if not record:

            connection.rollback()

            return False

        report = record["report_json"]

        if isinstance(report, str):

            report = json.loads(report)

        valid_weeks = {
            item["week"]
            for item in report["data"]["weekly_plan"]
        }

        if week_number not in valid_weeks:

            connection.rollback()

            return False

        cursor.execute("""
            INSERT INTO career_roadmap_progress (

                report_id,
                user_id,
                week_number,
                completed,
                completed_at

            )

            VALUES (

                %s,
                %s,
                %s,
                %s,
                CASE
                    WHEN %s = TRUE
                    THEN CURRENT_TIMESTAMP
                    ELSE NULL
                END
            )

            ON DUPLICATE KEY UPDATE

                completed = %s,

                completed_at = CASE
                    WHEN %s = TRUE
                    THEN COALESCE(
                        completed_at,
                        CURRENT_TIMESTAMP
                    )
                    ELSE NULL
                END

        """, (

            report_id,
            user_id,
            week_number,
            completed,
            completed,
            completed,
            completed
        ))

        connection.commit()

        return True

    except Exception:

        connection.rollback()

        raise

    finally:

        try:

            if cursor is not None:
                cursor.close()

        finally:

            connection.close()


# Retrieve career development statistics
def get_career_statistics(user_id):

    connection = get_connection()
    cursor = None

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        cursor.execute("""
            SELECT

                COUNT(*) AS total_reports,

                COUNT(
                    CASE
                        WHEN report_type = 'learning_roadmap'
                        THEN 1
                    END
                ) AS total_roadmaps,

                COUNT(
                    CASE
                        WHEN report_type = 'career_paths'
                        THEN 1
                    END
                ) AS career_explorations,

                COUNT(
                    CASE
                        WHEN report_type IN (
                            'reality_check',
                            'job_readiness'
                        )
                        THEN 1
                    END
                ) AS total_assessments

            FROM career_reports

            WHERE user_id = %s

        """, (user_id,))

        statistics = cursor.fetchone()

        cursor.execute("""
            SELECT COUNT(*) AS completed_milestones

            FROM career_roadmap_progress

            WHERE user_id = %s
              AND completed = TRUE

        """, (user_id,))

        statistics.update(
            cursor.fetchone()
        )

        return statistics

    finally:

        try:

            if cursor is not None:
                cursor.close()

        finally:

            connection.close()


# Retrieve preparation score history
def get_career_score_history(user_id):

    connection = get_connection()
    cursor = None

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        cursor.execute("""
            SELECT

                report_id,
                report_type,
                target_role,
                score,
                evaluation_type,
                created_at

            FROM career_reports

            WHERE user_id = %s

              AND report_type IN (
                  'reality_check',
                  'job_readiness'
              )

              AND score IS NOT NULL

            ORDER BY
                created_at ASC,
                report_id ASC

        """, (user_id,))

        return cursor.fetchall()

    finally:

        try:

            if cursor is not None:
                cursor.close()

        finally:

            connection.close()
