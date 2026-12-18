import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    APP_NAME = os.getenv("APP_NAME", "ResuCore")
    APP_ENV = os.getenv("APP_ENV", "development")

    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", "3306"))
    DB_USER = os.getenv("DB_USER")
    DB_PASSWORD = os.getenv("DB_PASSWORD")
    DB_NAME = os.getenv("DB_NAME", "resucore_db")
    DB_POOL_SIZE = int(os.getenv("DB_POOL_SIZE", "3"))

    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")