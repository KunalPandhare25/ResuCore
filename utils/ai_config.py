
import os

from pathlib import Path
from dotenv import load_dotenv


# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent


# Load environment variables
load_dotenv(BASE_DIR / ".env")


# Gemini configuration
class AIConfig:

    API_KEY = os.getenv(
        "GEMINI_API_KEY",
        ""
    ).strip()

    MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
     ).strip()

    ENABLED = (
        os.getenv(
            "GEMINI_ENABLED",
            "false"
        ).strip().lower()
        in {"true", "1", "yes"}
    )

    TEMPERATURE = 0.3

    MAX_OUTPUT_TOKENS = 4096

    MAX_INPUT_CHARACTERS = 20000

    TIMEOUT_MS = 120000
    
    DAILY_REQUEST_LIMIT = 20

    REQUEST_COOLDOWN = 10


# Validate AI configuration
def validate_ai_config():

    if not AIConfig.ENABLED:

        return {
            "success": False,
            "message": "AI features are currently disabled."
        }

    if not AIConfig.API_KEY:

        return {
            "success": False,
            "message": "Gemini API key is not configured."
        }

    if AIConfig.API_KEY == "your_actual_api_key_here":

        return {
            "success": False,
            "message": "Configure a valid Gemini API key."
        }

    if not AIConfig.MODEL:

        return {
            "success": False,
            "message": "Gemini model is not configured."
        }

    return {
        "success": True,
        "message": "AI configuration is valid.",
        "model": AIConfig.MODEL
    }
