"""
CivicConnect AI
Authentication and Profile Management
"""

from datetime import datetime, timedelta, timezone
import streamlit as st

from config import SESSION_TIMEOUT_MINUTES
from database import SessionLocal, User
from security import (
    hash_password,
    verify_password,
    validate_email,
    validate_password,
)


def register_user(
    name: str,
    email: str,
    password: str,
    confirm_password: str,
):
    """
    Register a new citizen account.

    Returns:
        (success: bool, message: str)
    """
    name = name.strip() if isinstance(name, str) else ""
    email = email.strip().lower() if isinstance(email, str) else ""

    if not name:
        return False, "Please enter your full name."

    if len(name) > 100:
        return False, "Name must be 100 characters or fewer."

    if not validate_email(email):
        return False, "Please enter a valid email address."

    is_valid, message = validate_password(password)
    if not is_valid:
        return False, message

    if password != confirm_password:
        return False, "Passwords do not match."

    db = SessionLocal()
    try:
        existing_user = (
            db.query(User)
            .filter(User.email == email)
            .first()
        )
        if existing_user:
            return False, "An account with this email already exists."

        new_user = User(
            name=name,
            email=email,
            password_hash=hash_password(password),
            role="citizen",
            is_active=True,
        )
        db.add(new_user)
        db.commit()

        return True, "Account created successfully. Please log in."
    except Exception:
        db.rollback()
        return False, "Registration failed. Please try again."
    finally:
        db.close()


def login_user(email: str, password: str):
    """
    Authenticate a user and return their basic account details.

    Returns:
        User dictionary on success, otherwise None.
    """
    email = email.strip().lower() if isinstance(email, str) else ""

    if not email or not password:
        return None

    db = SessionLocal()
    try:
        user = (
            db.query(User)
            .filter(User.email == email)
            .first()
        )
        if not user or not user.is_active:
            return None

        if not verify_password(password, user.password_hash):
            return None

        return {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "created_at": user.created_at,
        }
    except Exception:
        return None
    finally:
        db.close()


def update_user_profile(user_id: int, new_name: str) -> tuple[bool, str]:
    """Update a user's display name."""
    cleaned_name = new_name.strip() if isinstance(new_name, str) else ""
    if not cleaned_name:
        return False, "Name cannot be empty."
    if len(cleaned_name) > 100:
        return False, "Name must be 100 characters or fewer."

    db = SessionLocal()
    try:
        user = (
            db.query(User)
            .filter(User.id == user_id, User.is_active.is_(True))
            .first()
        )
        if not user:
            return False, "User account not found."

        user.name = cleaned_name
        db.commit()
        return True, "Profile updated successfully."
    except Exception:
        db.rollback()
        return False, "Unable to update profile. Please try again."
    finally:
        db.close()


def change_user_password(
    user_id: int,
    current_password: str,
    new_password: str,
    confirm_password: str,
) -> tuple[bool, str]:
    """Verify current password and update to a new strong password."""
    if not current_password:
        return False, "Please enter your current password."

    is_valid, message = validate_password(new_password)
    if not is_valid:
        return False, message

    if new_password != confirm_password:
        return False, "New passwords do not match."

    if new_password == current_password:
        return False, "New password must be different from your current password."

    db = SessionLocal()
    try:
        user = (
            db.query(User)
            .filter(User.id == user_id, User.is_active.is_(True))
            .first()
        )
        if not user:
            return False, "User account not found."

        if not verify_password(current_password, user.password_hash):
            return False, "Current password is incorrect."

        user.password_hash = hash_password(new_password)
        db.commit()
        return True, "Password updated successfully."
    except Exception:
        db.rollback()
        return False, "Unable to update password. Please try again."
    finally:
        db.close()


def is_session_expired(login_time) -> bool:
    """Check whether the user's session has exceeded SESSION_TIMEOUT_MINUTES."""
    if not login_time or not isinstance(login_time, datetime):
        return False
    now = datetime.now(timezone.utc)
    if login_time.tzinfo is None:
        login_time = login_time.replace(tzinfo=timezone.utc)
    return (now - login_time) > timedelta(minutes=SESSION_TIMEOUT_MINUTES)


def logout():
    """Clear the logged-in user's Streamlit session."""
    keys_to_clear = [
        "user",
        "authenticated",
        "login_time",
        "last_issue_result",
        "admin_ai_briefing",
    ]
    for key in keys_to_clear:
        st.session_state.pop(key, None)

    st.rerun()
