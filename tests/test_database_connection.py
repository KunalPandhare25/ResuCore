from unittest.mock import patch, MagicMock

import pytest

from config import Config

from database.db_connection import (
    get_connection,
    database_connection
)


# Verify connection pooling configuration
def test_connection_pool_configuration():

    with patch(
        "database.db_connection.mysql.connector.connect"
    ) as connect:

        get_connection()

        arguments = connect.call_args.kwargs

        assert arguments["pool_name"] == "resucore_pool"
        assert arguments["pool_size"] == Config.DB_POOL_SIZE
        assert arguments["pool_reset_session"] is True
        assert arguments["connection_timeout"] == 10


# Verify connection retrieval
def test_get_connection():

    connection = MagicMock()

    with patch(
        "database.db_connection.mysql.connector.connect",
        return_value=connection
    ):

        assert get_connection() is connection


# Verify connection cleanup
def test_database_connection_cleanup():

    connection = MagicMock()

    with patch(
        "database.db_connection.get_connection",
        return_value=connection
    ):

        with database_connection() as result:

            assert result is connection

        connection.close.assert_called_once()


# Verify cleanup after exceptions
def test_database_connection_exception():

    connection = MagicMock()

    with patch(
        "database.db_connection.get_connection",
        return_value=connection
    ):

        with pytest.raises(RuntimeError):

            with database_connection():

                raise RuntimeError(
                    "Database operation failed."
                )

        connection.close.assert_called_once()