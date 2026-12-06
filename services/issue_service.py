"""
CivicConnect AI
Issue & Category Management Service
"""

import json
import logging

from sqlalchemy import desc

from config import (
    ISSUE_CATEGORIES,
    ISSUE_PRIORITIES,
    ISSUE_STATUSES,
)
from database import (
    SessionLocal,
    User,
    Issue,
    IssueCategory,
    AuditLog,
    utc_now,
)
from security import generate_tracking_id
from services.ai_service import analyze_issue, AIServiceError

logger = logging.getLogger(__name__)


def _issue_to_dict(issue: Issue) -> dict:
    """Convert an Issue database object into a safe dictionary."""
    return {
        "id": issue.id,
        "tracking_id": issue.tracking_id,
        "reporter_id": issue.reporter_id,
        "title": issue.title,
        "description": issue.description,
        "category": issue.category,
        "location": issue.location,
        "latitude": issue.latitude,
        "longitude": issue.longitude,
        "image_path": issue.image_path,
        "status": issue.status,
        "priority": issue.priority,
        "ai_summary": issue.ai_summary,
        "ai_analysis": issue.ai_analysis,
        "ai_suggested_department": issue.ai_suggested_department,
        "ai_confidence": issue.ai_confidence,
        "assigned_department": issue.assigned_department,
        "admin_note": issue.admin_note,
        "created_at": issue.created_at,
        "updated_at": issue.updated_at,
        "resolved_at": issue.resolved_at,
    }


def get_issue_categories(active_only: bool = True) -> list[dict]:
    """Return issue categories from the database (seeded with defaults if empty)."""
    db = SessionLocal()
    try:
        query = db.query(IssueCategory)
        if active_only:
            query = query.filter(IssueCategory.is_active.is_(True))
        rows = query.order_by(IssueCategory.id.asc()).all()

        if not rows and active_only:
            return [
                {"id": idx + 1, "name": name, "is_active": True}
                for idx, name in enumerate(ISSUE_CATEGORIES)
            ]

        return [
            {
                "id": row.id,
                "name": row.name,
                "is_active": row.is_active,
            }
            for row in rows
        ]
    finally:
        db.close()


def get_active_category_names() -> list[str]:
    """Return list of active category names."""
    return [item["name"] for item in get_issue_categories(active_only=True)]


def add_issue_category(actor_id: int, name: str) -> dict:
    """Allow an active administrator to add a new issue category."""
    cleaned = str(name).strip() if name else ""
    if not cleaned or len(cleaned) > 100:
        raise ValueError("Category name must be between 1 and 100 characters.")

    db = SessionLocal()
    try:
        actor = (
            db.query(User)
            .filter(User.id == actor_id, User.is_active.is_(True))
            .first()
        )
        if not actor or actor.role != "admin":
            raise PermissionError("Only active administrators can manage categories.")

        existing = (
            db.query(IssueCategory)
            .filter(IssueCategory.name.ilike(cleaned))
            .first()
        )
        if existing:
            raise ValueError("This category already exists.")

        category = IssueCategory(name=cleaned, is_active=True)
        db.add(category)
        db.commit()
        db.refresh(category)
        return {"id": category.id, "name": category.name, "is_active": category.is_active}
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def toggle_issue_category(actor_id: int, category_id: int, is_active: bool) -> dict:
    """Allow an active administrator to activate or deactivate a category."""
    db = SessionLocal()
    try:
        actor = (
            db.query(User)
            .filter(User.id == actor_id, User.is_active.is_(True))
            .first()
        )
        if not actor or actor.role != "admin":
            raise PermissionError("Only active administrators can manage categories.")

        category = db.query(IssueCategory).filter(IssueCategory.id == category_id).first()
        if not category:
            raise ValueError("Category not found.")

        category.is_active = bool(is_active)
        db.commit()
        db.refresh(category)
        return {"id": category.id, "name": category.name, "is_active": category.is_active}
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def create_issue(
    user_id: int,
    title: str,
    description: str,
    category: str,
    location: str,
    image_path: str = None,
    latitude: float = None,
    longitude: float = None,
) -> dict:
    """
    Create a citizen complaint and analyze it using Gemini.

    If Gemini is unavailable, the complaint is still saved
    with the citizen-selected category and Medium priority.
    """
    title = str(title).strip()
    description = str(description).strip()
    category = str(category).strip()
    location = str(location).strip()

    if not title or not description or not location:
        raise ValueError("Title, description and location are required.")

    if len(title) > 200:
        raise ValueError("Title must not exceed 200 characters.")

    if len(description) > 5000:
        raise ValueError("Description must not exceed 5000 characters.")

    if len(location) > 300:
        raise ValueError("Location must not exceed 300 characters.")

    active_categories = get_active_category_names()
    if category not in active_categories and category not in ISSUE_CATEGORIES:
        raise ValueError("Please select a valid issue category.")

    if latitude is not None and not -90 <= float(latitude) <= 90:
        raise ValueError("Invalid latitude.")

    if longitude is not None and not -180 <= float(longitude) <= 180:
        raise ValueError("Invalid longitude.")

    db = SessionLocal()
    try:
        reporter = (
            db.query(User)
            .filter(User.id == user_id, User.is_active.is_(True))
            .first()
        )
        if not reporter:
            raise ValueError("Your account is unavailable. Please log in again.")

        ai_result = None
        try:
            ai_result = analyze_issue(
                title=title,
                description=description,
                location=location,
                allowed_categories=active_categories,
            )
        except AIServiceError:
            logger.warning("Gemini analysis unavailable for a new issue.")
        except Exception:
            logger.exception("Unexpected AI analysis error.")

        final_category = ai_result["category"] if ai_result else category
        final_priority = ai_result["priority"] if ai_result else "Medium"

        tracking_id = generate_tracking_id()
        while db.query(Issue).filter(Issue.tracking_id == tracking_id).first():
            tracking_id = generate_tracking_id()

        issue = Issue(
            tracking_id=tracking_id,
            reporter_id=reporter.id,
            title=title,
            description=description,
            category=final_category,
            location=location,
            latitude=latitude,
            longitude=longitude,
            image_path=image_path,
            status="Submitted",
            priority=final_priority,
            ai_summary=ai_result["summary"] if ai_result else None,
            ai_analysis=json.dumps(ai_result) if ai_result else None,
            ai_suggested_department=(
                ai_result["suggested_department"] if ai_result else None
            ),
            ai_confidence=ai_result["confidence"] if ai_result else None,
        )

        db.add(issue)
        db.flush()

        audit = AuditLog(
            issue_id=issue.id,
            actor_id=reporter.id,
            action="ISSUE_SUBMITTED",
            old_value=None,
            new_value="Submitted",
            note="Citizen submitted a new civic issue.",
        )
        db.add(audit)
        db.commit()
        db.refresh(issue)

        result = _issue_to_dict(issue)
        result["ai_available"] = ai_result is not None
        return result

    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def get_user_issues(user_id: int) -> list:
    """Retrieve all complaints submitted by a particular citizen."""
    db = SessionLocal()
    try:
        user = (
            db.query(User)
            .filter(User.id == user_id, User.is_active.is_(True))
            .first()
        )
        if not user:
            return []

        issues = (
            db.query(Issue)
            .filter(Issue.reporter_id == user_id)
            .order_by(desc(Issue.created_at))
            .all()
        )
        return [_issue_to_dict(issue) for issue in issues]
    finally:
        db.close()


def get_all_issues(
    status: str = None,
    category: str = None,
    priority: str = None,
    search: str = None,
    limit: int = 500,
) -> list:
    """Retrieve issues for the operations dashboard using database filtering."""
    db = SessionLocal()
    try:
        query = db.query(Issue)

        if status and status != "All":
            query = query.filter(Issue.status == status)

        if category and category != "All":
            query = query.filter(Issue.category == category)

        if priority and priority != "All":
            query = query.filter(Issue.priority == priority)

        if search and search.strip():
            term = f"%{search.strip()}%"
            query = query.filter(
                Issue.title.ilike(term)
                | Issue.description.ilike(term)
                | Issue.location.ilike(term)
                | Issue.tracking_id.ilike(term)
            )

        issues = (
            query.order_by(desc(Issue.created_at))
            .limit(max(1, min(int(limit), 1000)))
            .all()
        )
        return [_issue_to_dict(issue) for issue in issues]
    finally:
        db.close()


def get_issue_by_tracking_id(tracking_id: str) -> dict | None:
    """Find a complaint using its public tracking ID."""
    if not tracking_id:
        return None

    db = SessionLocal()
    try:
        issue = (
            db.query(Issue)
            .filter(Issue.tracking_id == tracking_id.strip().upper())
            .first()
        )
        return _issue_to_dict(issue) if issue else None
    finally:
        db.close()


def update_issue_status(
    issue_id: int,
    actor_id: int,
    new_status: str,
    admin_note: str = "",
    assigned_department: str = None,
    new_priority: str = None,
) -> dict:
    """
    Allow an active administrator to update an issue's status, priority,
    assigned department, and official note.
    Every successful update is recorded in the audit log.
    """
    if new_status not in ISSUE_STATUSES:
        raise ValueError("Invalid issue status.")

    if new_priority is not None and new_priority not in ISSUE_PRIORITIES:
        raise ValueError("Invalid issue priority.")

    admin_note = str(admin_note).strip()
    if len(admin_note) > 2000:
        raise ValueError("Admin note must not exceed 2000 characters.")

    if assigned_department is not None:
        assigned_department = str(assigned_department).strip()
        if len(assigned_department) > 150:
            raise ValueError("Department name is too long.")

    db = SessionLocal()
    try:
        actor = (
            db.query(User)
            .filter(User.id == actor_id, User.is_active.is_(True))
            .first()
        )
        if not actor or actor.role != "admin":
            raise PermissionError("Only active administrators can update issues.")

        issue = (
            db.query(Issue)
            .filter(Issue.id == issue_id)
            .with_for_update()
            .first()
        )
        if not issue:
            raise ValueError("Issue not found.")

        old_status = issue.status
        old_priority = issue.priority
        old_department = issue.assigned_department

        issue.status = new_status
        issue.updated_at = utc_now()

        if new_priority:
            issue.priority = new_priority

        if admin_note:
            issue.admin_note = admin_note

        if assigned_department is not None:
            issue.assigned_department = assigned_department or None

        if new_status == "Resolved":
            issue.resolved_at = utc_now()
        else:
            issue.resolved_at = None

        audit = AuditLog(
            issue_id=issue.id,
            actor_id=actor.id,
            action="ISSUE_UPDATED",
            old_value=json.dumps({
                "status": old_status,
                "priority": old_priority,
                "department": old_department,
            }),
            new_value=json.dumps({
                "status": issue.status,
                "priority": issue.priority,
                "department": issue.assigned_department,
            }),
            note=admin_note or "Issue updated by administrator.",
        )

        db.add(audit)
        db.commit()
        db.refresh(issue)

        return _issue_to_dict(issue)

    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def get_issue_audit_history(issue_id: int) -> list:
    """Retrieve the audit history of a complaint."""
    db = SessionLocal()
    try:
        logs = (
            db.query(AuditLog)
            .filter(AuditLog.issue_id == issue_id)
            .order_by(AuditLog.created_at.asc())
            .all()
        )
        return [
            {
                "id": log.id,
                "issue_id": log.issue_id,
                "actor_id": log.actor_id,
                "action": log.action,
                "old_value": log.old_value,
                "new_value": log.new_value,
                "note": log.note,
                "created_at": log.created_at,
            }
            for log in logs
        ]
    finally:
        db.close()
