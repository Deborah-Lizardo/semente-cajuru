import mysql.connector

import config


def get_db_connection():
    """Abre uma conexão com o MySQL usando os dados do .env."""
    return mysql.connector.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        database=config.DB_NAME,
    )
