import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, User, IssueCategory
from services import issue_service, analytics_service, export_service


@pytest.fixture
def test_db(monkeypatch):
    """Create an isolated in-memory database for issue, analytics, and export tests."""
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
    monkeypatch.setattr(analytics_service, "SessionLocal", TestingSessionLocal)

    db = TestingSessionLocal()
    for cat in ["Road Damage", "Garbage Management", "Water Leakage", "Streetlight Failure"]:
        db.add(IssueCategory(name=cat, is_active=True))

    citizen = User(
        name="Test Citizen",
        email="citizen@example.com",
        password_hash="test_hash",
        role="citizen",
        is_active=True,
    )
    admin = User(
        name="Test Administrator",
        email="admin@example.com",
        password_hash="test_hash",
        role="admin",
        is_active=True,
    )
    db.add_all([citizen, admin])
    db.commit()
    db.refresh(citizen)
    db.refresh(admin)

    yield {"db": db, "citizen": citizen, "admin": admin}

    db.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def fake_ai_analysis(*args, **kwargs):
    return {
        "category": "Road Damage",
        "priority": "High",
        "summary": "A damaged road needs repair.",
        "suggested_department": "Public Works Department",
        "confidence": 0.90,
        "reasoning": "The complaint describes road damage.",
        "safety_flag": False,
        "safety_reason": "",
    }


def test_create_and_track_issue_success(test_db, monkeypatch):
    monkeypatch.setattr(issue_service, "analyze_issue", fake_ai_analysis)
    citizen = test_db["citizen"]

    result = issue_service.create_issue(
        user_id=citizen.id,
        title="Large pothole on road",
        description="A large pothole is creating problems for commuters.",
        category="Road Damage",
        location="MG Road, Indore",
    )

    assert result["tracking_id"].startswith("CC-")
    assert result["category"] == "Road Damage"
    assert result["priority"] == "High"

    fetched = issue_service.get_issue_by_tracking_id(result["tracking_id"])
    assert fetched is not None
    assert fetched["id"] == result["id"]


def test_admin_can_update_status_and_priority_with_audit_log(test_db, monkeypatch):
    monkeypatch.setattr(issue_service, "analyze_issue", fake_ai_analysis)
    citizen = test_db["citizen"]
    admin = test_db["admin"]

    issue = issue_service.create_issue(
        user_id=citizen.id,
        title="Broken streetlight",
        description="The streetlight is not working.",
        category="Streetlight Failure",
        location="Vijay Nagar, Indore",
    )

    updated = issue_service.update_issue_status(
        issue_id=issue["id"],
        actor_id=admin.id,
        new_status="Resolved",
        admin_note="Streetlight bulb replaced.",
        assigned_department="Electrical Department",
        new_priority="Critical",
    )

    assert isinstance(updated, dict)
    assert updated["status"] == "Resolved"
    assert updated["priority"] == "Critical"
    assert updated["assigned_department"] == "Electrical Department"
    assert updated["resolved_at"] is not None

    history = issue_service.get_issue_audit_history(issue["id"])
    assert len(history) == 2
    assert history[1]["action"] == "ISSUE_UPDATED"


def test_analytics_and_exports_work_on_real_records(test_db, monkeypatch):
    monkeypatch.setattr(issue_service, "analyze_issue", fake_ai_analysis)
    citizen = test_db["citizen"]

    issue = issue_service.create_issue(
        user_id=citizen.id,
        title="Road damage near junction",
        description="Deep cracks in road.",
        category="Road Damage",
        location="Palasia, Indore",
    )

    data = analytics_service.get_analytics_data()
    assert data["summary"]["total_issues"] == 1
    assert "Road Damage" in data["category_distribution"]
    assert isinstance(data["daily_trend"], dict)

    csv_bytes = export_service.export_issues_csv([issue])
    xlsx_bytes = export_service.export_issues_excel([issue])
    pdf_bytes = export_service.export_issues_pdf([issue])
    single_pdf = export_service.export_single_issue_pdf(issue)

    assert len(csv_bytes) > 0
    assert len(xlsx_bytes) > 0
    assert pdf_bytes.startswith(b"%PDF")
    assert single_pdf.startswith(b"%PDF")
