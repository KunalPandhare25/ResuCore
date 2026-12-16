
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
    
    FALLBACK_MODEL = os.getenv(
    "GEMINI_FALLBACK_MODEL",
    ""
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
    
    DAILY_REQUEST_LIMIT = 100

    REQUEST_COOLDOWN = 3

    # AI retry configuration
    MAX_RETRY_ATTEMPTS = 3

    RETRY_INITIAL_DELAY = 5

    RETRY_BACKOFF_FACTOR = 2

    RETRYABLE_STATUS_CODES = {
        500,
        502,
        503,
        504
    }

    # Task-specific output token limits
    TASK_OUTPUT_TOKENS = {
        "feedback": 4096,
        "summary": 2048,
        "smart_rewrite": 4096,
        "job_tailoring": 4096,
        "learning_roadmap": 8192,
        "career_recommendations": 4096,
        "reality_check": 4096,
        "job_readiness": 4096,
        "interview_questions": 8192,
        "interview_evaluation": 4096,
        "interview_improvement": 4096
    }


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
