import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, User, IssueCategory
from services import issue_service, notification_service


@pytest.fixture
def perm_db(monkeypatch):
    """Create an isolated in-memory database for RBAC permission tests."""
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

    monkeypatch.setattr(issue_service, "SessionLocal", TestingSessionLocal)
    monkeypatch.setattr(notification_service, "SessionLocal", TestingSessionLocal)

    db = TestingSessionLocal()
    db.add(IssueCategory(name="Road Damage", is_active=True))

    citizen1 = User(
        name="Citizen One",
        email="c1@example.com",
        password_hash="hash",
        role="citizen",
        is_active=True,
    )
    citizen2 = User(
        name="Citizen Two",
        email="c2@example.com",
        password_hash="hash",
        role="citizen",
        is_active=True,
    )
    db.add_all([citizen1, citizen2])
    db.commit()
    db.refresh(citizen1)
    db.refresh(citizen2)

    yield {"citizen1": citizen1, "citizen2": citizen2}

    db.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_citizen_cannot_update_issue_status_or_priority(perm_db, monkeypatch):
    monkeypatch.setattr(
        issue_service,
        "analyze_issue",
        lambda **kwargs: {
            "category": "Road Damage",
            "priority": "Medium",
            "summary": "Summary",
            "suggested_department": "Roads",
            "confidence": 0.8,
            "reasoning": "Reason",
            "safety_flag": False,
            "safety_reason": "",
        },
    )
    c1 = perm_db["citizen1"]
    c2 = perm_db["citizen2"]

    issue = issue_service.create_issue(
        user_id=c1.id,
        title="Pothole",
        description="Large pothole.",
        category="Road Damage",
        location="Indore",
    )

    with pytest.raises(PermissionError):
        issue_service.update_issue_status(
            issue_id=issue["id"],
            actor_id=c2.id,
            new_status="Resolved",
            new_priority="Critical",
        )


def test_citizen_cannot_manage_categories(perm_db):
    c1 = perm_db["citizen1"]
    with pytest.raises(PermissionError):
        issue_service.add_issue_category(c1.id, "Noise Pollution")
