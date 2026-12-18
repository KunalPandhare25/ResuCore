from database.db_connection import database_connection


# Find user by email
def get_user_by_email(email):
    with database_connection() as connection:
        cursor = connection.cursor(dictionary=True)

        try:
            query = """
                SELECT
                    user_id,
                    full_name,
                    email,
                    password_hash,
                    auth_version
                FROM users
                WHERE email = %s
            """

            cursor.execute(query, (email,))

            return cursor.fetchone()

        finally:
            cursor.close()


# Create new user
def create_user(full_name, email, password_hash):
    with database_connection() as connection:
        cursor = connection.cursor()

        try:
            query = """
                INSERT INTO users
                (full_name, email, password_hash)
                VALUES (%s, %s, %s)
            """

            cursor.execute(
                query,
                (full_name, email, password_hash)
            )

            connection.commit()

            return cursor.lastrowid

        except Exception:
            connection.rollback()
            raise

        finally:
            cursor.close()