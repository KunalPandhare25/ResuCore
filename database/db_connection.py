import mysql.connector

from contextlib import contextmanager

from config import Config


# Retrieve a pooled database connection
def get_connection():

    return mysql.connector.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME,
        connection_timeout=10,
        pool_name="resucore_pool",
        pool_size=Config.DB_POOL_SIZE,
        pool_reset_session=True
    )


# Manage connection lifecycle
@contextmanager
def database_connection():

    connection = get_connection()

    try:
        yield connection

    finally:
        connection.close()