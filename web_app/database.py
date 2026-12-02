import psycopg2
from flask import current_app

def connect_db():
    """Open a PostgreSQL connection using web-app configuration."""
    try:
        return psycopg2.connect(
            host=current_app.config["DB_HOST"],
            port=current_app.config["DB_PORT"],
            database=current_app.config["DB_NAME"],
            user=current_app.config["DB_USER"],
            password=current_app.config["DB_PASSWORD"],
        )
    except psycopg2.Error:
        current_app.logger.exception("Database connection failed")
        return None
