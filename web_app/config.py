import os

class Config:
    
    SECRET_KEY = os.getenv("SECRET_KEY", "replace-this-with-a-long-random-secret")
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = os.getenv("DB_PORT", "5432")
    DB_NAME = os.getenv("DB_NAME", "bookstore_db")
    DB_USER = os.getenv("DB_USER", "postgres")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "root")
    
    DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"
