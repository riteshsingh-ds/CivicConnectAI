
import re
import secrets
from pathlib import Path

import bcrypt

from config import MIN_PASSWORD_LENGTH


def hash_password(password: str) -> str:
    """
    Convert a plain-text password into a secure bcrypt hash.
    Never store the original password in the database.
    """
    if not isinstance(password, str) or not password:
        raise ValueError("Password cannot be empty.")

    password_bytes = password.encode("utf-8")

    hashed = bcrypt.hashpw(
        password_bytes,
        bcrypt.gensalt(rounds=12)
    )

    return hashed.decode("utf-8")


def verify_password(password: str, hashed_password: str) -> bool:
    """
    Check whether the entered password matches the stored hash.
    """
    if not isinstance(password, str) or not isinstance(hashed_password, str):
        return False

    try:
        return bcrypt.checkpw(
            password.encode("utf-8"),
            hashed_password.encode("utf-8")
        )
    except (ValueError, TypeError):
        return False


def validate_email(email: str) -> bool:
    """
    Basic email format validation.
    """
    if not isinstance(email, str):
        return False

    email = email.strip()

    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    return bool(re.fullmatch(pattern, email))


def validate_password(password: str) -> tuple[bool, str]:
    """
    Validate password length and basic complexity.
    """
    if not isinstance(password, str):
        return False, "Invalid password."

    if len(password) < MIN_PASSWORD_LENGTH:
        return False, (
            f"Password must contain at least "
            f"{MIN_PASSWORD_LENGTH} characters."
        )

    if not re.search(r"[A-Z]", password):
        return False, "Include at least one uppercase letter."

    if not re.search(r"[a-z]", password):
        return False, "Include at least one lowercase letter."

    if not re.search(r"\d", password):
        return False, "Include at least one number."

    return True, "Password is valid."


def generate_tracking_id() -> str:
    """
    Generate a unique-looking civic issue tracking ID.
    """
    random_part = secrets.token_hex(5).upper()

    return f"CC-{random_part}"


def sanitize_filename(filename: str) -> str:
    """
    Remove unsafe characters from an uploaded filename.
    """
    if not isinstance(filename, str):
        return "upload"

    # Keep only the filename, not any supplied directory path.
    filename = Path(filename).name

    # Remove characters outside letters, numbers, dots,
    # underscores, and hyphens.
    safe_name = re.sub(
        r"[^A-Za-z0-9._-]",
        "_",
        filename
    )

    # Avoid hidden or empty filenames.
    safe_name = safe_name.strip("._")

    return safe_name[:100] if safe_name else "upload"
