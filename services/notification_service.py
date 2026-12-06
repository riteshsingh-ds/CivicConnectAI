
from sqlalchemy import desc

from database import SessionLocal, Notification, Issue, User


def create_notification(
    user_id: int,
    title: str,
    message: str,
    issue_id: int = None,
    notification_type: str = "info"
) -> dict:
    """
    Create a notification for an active user.
    """

    title = str(title).strip()
    message = str(message).strip()

    if not title or not message:
        raise ValueError("Notification title and message are required.")

    if len(title) > 200 or len(message) > 2000:
        raise ValueError("Notification content is too long.")

    allowed_types = {
        "info",
        "success",
        "warning",
        "error"
    }

    if notification_type not in allowed_types:
        raise ValueError("Invalid notification type.")

    db = SessionLocal()

    try:
        user = (
            db.query(User)
            .filter(
                User.id == user_id,
                User.is_active.is_(True)
            )
            .first()
        )

        if not user:
            raise ValueError("User account not found.")

        if issue_id is not None:
            issue = (
                db.query(Issue)
                .filter(
                    Issue.id == issue_id,
                    Issue.reporter_id == user_id
                )
                .first()
            )

            if not issue:
                raise ValueError("Issue not found for this user.")

        notification = Notification(
            user_id=user_id,
            issue_id=issue_id,
            title=title,
            message=message,
            notification_type=notification_type,
            is_read=False
        )

        db.add(notification)
        db.commit()
        db.refresh(notification)

        return {
            "id": notification.id,
            "user_id": notification.user_id,
            "issue_id": notification.issue_id,
            "title": notification.title,
            "message": notification.message,
            "notification_type": notification.notification_type,
            "is_read": notification.is_read,
            "created_at": notification.created_at
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def get_user_notifications(
    user_id: int,
    limit: int = 50
) -> list:
    """
    Retrieve notifications belonging to a specific user.
    """

    db = SessionLocal()

    try:
        notifications = (
            db.query(Notification)
            .filter(Notification.user_id == user_id)
            .order_by(desc(Notification.created_at))
            .limit(max(1, min(int(limit), 200)))
            .all()
        )

        return [
            {
                "id": item.id,
                "issue_id": item.issue_id,
                "title": item.title,
                "message": item.message,
                "notification_type": item.notification_type,
                "is_read": item.is_read,
                "created_at": item.created_at
            }
            for item in notifications
        ]

    finally:
        db.close()


def get_unread_count(user_id: int) -> int:
    """
    Return the number of unread notifications.
    """

    db = SessionLocal()

    try:
        return (
            db.query(Notification)
            .filter(
                Notification.user_id == user_id,
                Notification.is_read.is_(False)
            )
            .count()
        )

    finally:
        db.close()


def mark_notification_read(
    notification_id: int,
    user_id: int
) -> bool:
    """
    Mark one of the user's notifications as read.
    """

    db = SessionLocal()

    try:
        notification = (
            db.query(Notification)
            .filter(
                Notification.id == notification_id,
                Notification.user_id == user_id
            )
            .first()
        )

        if not notification:
            return False

        notification.is_read = True

        db.commit()

        return True

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def mark_all_notifications_read(user_id: int) -> int:
    """
    Mark all notifications belonging to a user as read.
    """

    db = SessionLocal()

    try:
        notifications = (
            db.query(Notification)
            .filter(
                Notification.user_id == user_id,
                Notification.is_read.is_(False)
            )
            .all()
        )

        for notification in notifications:
            notification.is_read = True

        db.commit()

        return len(notifications)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def notify_issue_status_change(issue_id: int):
    """
    Notify the citizen when an issue status changes.

    Call this after a successful administrator status update.
    """

    db = SessionLocal()

    try:
        issue = (
            db.query(Issue)
            .filter(Issue.id == issue_id)
            .first()
        )

        if not issue:
            raise ValueError("Issue not found.")

        status_messages = {
            "Submitted": (
                "Complaint submitted",
                "Your civic complaint has been submitted successfully.",
                "info"
            ),
            "In Progress": (
                "Work in progress",
                "Your civic complaint is now being processed.",
                "warning"
            ),
            "Resolved": (
                "Complaint resolved",
                "Your civic complaint has been marked as resolved.",
                "success"
            ),
            "Rejected": (
                "Complaint rejected",
                "Your civic complaint has been rejected. Please review the administrator's note.",
                "error"
            )
        }

        if issue.status not in status_messages:
            raise ValueError("Unknown complaint status.")

        title, message, notification_type = status_messages[
            issue.status
        ]

        # Create notification using the existing service.
        user_id = issue.reporter_id
        current_issue_id = issue.id

    finally:
        db.close()

    return create_notification(
        user_id=user_id,
        title=title,
        message=message,
        issue_id=current_issue_id,
        notification_type=notification_type
    )
