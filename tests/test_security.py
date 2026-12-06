
import re

from security import (
    hash_password,
    verify_password,
    validate_email,
    validate_password,
    generate_tracking_id,
)


def is_valid_password(password):
    """Support boolean or (boolean, message) validation results."""
    result = validate_password(password)

    if isinstance(result, tuple):
        return result[0]

    return result


def test_password_hash_is_not_plain_text():
    password = "StrongPass123"

    hashed = hash_password(password)

    assert hashed != password
    assert verify_password(password, hashed)


def test_wrong_password_is_rejected():
    password = "StrongPass123"

    hashed = hash_password(password)

    assert not verify_password("WrongPass123", hashed)


def test_valid_email():
    assert validate_email("student@example.com")


def test_invalid_email():
    assert not validate_email("invalid-email")


def test_strong_password():
    assert is_valid_password("StrongPass123")


def test_weak_password():
    assert not is_valid_password("weak")


def test_tracking_id_format():
    tracking_id = generate_tracking_id()

    assert re.fullmatch(r"CC-[A-F0-9]{10}", tracking_id)
