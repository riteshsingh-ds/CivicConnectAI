"""
CivicConnect AI
Centralized Application Configuration
"""

import os
from pathlib import Path

from dotenv import load_dotenv


# --------------------------------------------------
# 1. LOAD ENVIRONMENT VARIABLES
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")


def _get_secret(key: str, default: str = "") -> str:
    """Read configuration from environment variables or Streamlit secrets."""
    value = os.getenv(key)
    if value is not None and str(value).strip() != "":
        return str(value).strip()

    try:
        import streamlit as st

        if key in st.secrets:
            return str(st.secrets[key]).strip()
    except Exception:
        pass

    return default


# --------------------------------------------------
# 2. APPLICATION SETTINGS
# --------------------------------------------------

APP_NAME = "CivicConnect AI"
HACKATHON_NAME = "MLH HACKDAYS 3.0"
HACKATHON_EDITION = "VERSION BETA"
PROJECT_TITLE = "Smart Civic Intelligence & Issue Resolution Platform"
PROBLEM_STATEMENT = "Problem Statement 04 — CivicConnect, Smart Civic Issue Reporting System"
APP_VERSION = "1.0.0"

APP_ENV = _get_secret("APP_ENV", "development")
DEBUG = _get_secret("DEBUG", "False").lower() == "true"


# --------------------------------------------------
# 3. GEMINI API CONFIGURATION
# --------------------------------------------------

GEMINI_API_KEY = _get_secret("GEMINI_API_KEY", "")
GEMINI_MODEL = _get_secret("GEMINI_MODEL", "gemini-2.5-flash")


# --------------------------------------------------
# 4. DATABASE CONFIGURATION
# --------------------------------------------------

DATABASE_URL = _get_secret(
    "DATABASE_URL",
    f"sqlite:///{(BASE_DIR / 'civicconnect.db').as_posix()}",
)


# --------------------------------------------------
# 5. ADMIN CONFIGURATION
# --------------------------------------------------

ADMIN_NAME = _get_secret("ADMIN_NAME", "CivicConnect Administrator")
ADMIN_EMAIL = _get_secret("ADMIN_EMAIL", "").lower()
ADMIN_PASSWORD = _get_secret("ADMIN_PASSWORD", "")


# --------------------------------------------------
# 6. UPLOAD CONFIGURATION
# --------------------------------------------------

UPLOAD_DIR = BASE_DIR / "uploads"
MAX_UPLOAD_SIZE_MB = int(_get_secret("MAX_UPLOAD_SIZE_MB", "5"))
ALLOWED_IMAGE_TYPES = ["jpg", "jpeg", "png", "webp"]


# --------------------------------------------------
# 7. ISSUE CONFIGURATION
# --------------------------------------------------

ISSUE_CATEGORIES = [
    "Road Damage",
    "Garbage Management",
    "Water Leakage",
    "Streetlight Failure",
    "Drainage Problem",
    "Public Safety",
    "Other",
]

ISSUE_STATUSES = [
    "Submitted",
    "In Progress",
    "Resolved",
    "Rejected",
]

ISSUE_PRIORITIES = [
    "Low",
    "Medium",
    "High",
    "Critical",
]


# --------------------------------------------------
# 8. SECURITY CONFIGURATION
# --------------------------------------------------

MIN_PASSWORD_LENGTH = 8
SESSION_TIMEOUT_MINUTES = int(_get_secret("SESSION_TIMEOUT_MINUTES", "60"))


# --------------------------------------------------
# 9. DIRECTORY INITIALIZATION
# --------------------------------------------------

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 10. CONFIGURATION VALIDATION
# --------------------------------------------------

def validate_gemini_config():
    """Check whether Gemini API key is configured."""
    if not GEMINI_API_KEY:
        return False, (
            "Gemini API key is missing. "
            "Add GEMINI_API_KEY to your .env file or Streamlit secrets."
        )
    return True, "Gemini configuration is ready."


def get_app_info():
    """Return core application metadata."""
    return {
        "name": APP_NAME,
        "hackathon": HACKATHON_NAME,
        "edition": HACKATHON_EDITION,
        "title": PROJECT_TITLE,
        "problem_statement": PROBLEM_STATEMENT,
        "version": APP_VERSION,
        "environment": APP_ENV,
        "gemini_model": GEMINI_MODEL,
    }
