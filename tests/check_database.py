import mysql.connector
from database.db_connection import database_connection


def check_database():
    try:
        with database_connection() as connection:
            cursor = connection.cursor()

            try:
                cursor.execute("SELECT DATABASE()")
                database_name = cursor.fetchone()[0]

                print("Database connected successfully!")
                print(f"Database: {database_name}")

                cursor.execute("SHOW TABLES")
                tables = cursor.fetchall()

                print("\nAvailable tables:")

                for table in tables:
                    print(f"- {table[0]}")

            finally:
                cursor.close()

    except mysql.connector.Error as error:
        print(f"Database connection failed. Error code: {error.errno}")


if __name__ == "__main__":
    check_database()