import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import auth
from database import Base


@pytest.fixture
def auth_db(monkeypatch):
    """Create an isolated in-memory database for authentication tests."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )
    Base.metadata.create_all(bind=engine)
    monkeypatch.setattr(auth, "SessionLocal", TestingSessionLocal)

    yield TestingSessionLocal

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_register_and_login_success(auth_db):
    ok, msg = auth.register_user(
        "Aarav Sharma",
        "aarav@example.com",
        "StrongPass123",
        "StrongPass123",
    )
    assert ok is True
    assert "successfully" in msg.lower()

    user = auth.login_user("aarav@example.com", "StrongPass123")
    assert user is not None
    assert user["email"] == "aarav@example.com"
    assert user["role"] == "citizen"


def test_duplicate_email_rejected(auth_db):
    auth.register_user("User One", "dup@example.com", "StrongPass123", "StrongPass123")
    ok, msg = auth.register_user("User Two", "dup@example.com", "StrongPass123", "StrongPass123")
    assert ok is False
    assert "already exists" in msg.lower()


def test_wrong_password_login_fails(auth_db):
    auth.register_user("Test User", "user@example.com", "StrongPass123", "StrongPass123")
    assert auth.login_user("user@example.com", "WrongPass999") is None


def test_profile_update_and_password_change(auth_db):
    auth.register_user("Old Name", "profile@example.com", "StrongPass123", "StrongPass123")
    user = auth.login_user("profile@example.com", "StrongPass123")

    ok, _ = auth.update_user_profile(user["id"], "New Name")
    assert ok is True

    ok_pw, _ = auth.change_user_password(
        user["id"],
        "StrongPass123",
        "NewStrongPass456",
        "NewStrongPass456",
    )
    assert ok_pw is True

    assert auth.login_user("profile@example.com", "StrongPass123") is None
    updated_user = auth.login_user("profile@example.com", "NewStrongPass456")
    assert updated_user is not None
    assert updated_user["name"] == "New Name"
