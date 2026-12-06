"""
CivicConnect AI
Database Engine, ORM Models, and Initialization
"""

from datetime import datetime, timezone

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Text,
    DateTime,
    Boolean,
    ForeignKey,
    Float,
    Index,
)
from sqlalchemy.orm import (
    declarative_base,
    sessionmaker,
    relationship,
)

import logging
from config import BASE_DIR, DATABASE_URL, ISSUE_CATEGORIES

_db_logger = logging.getLogger(__name__)
SQLITE_FALLBACK_URL = f"sqlite:///{(BASE_DIR / 'civicconnect.db').as_posix()}"


# --------------------------------------------------
# 1. DATABASE ENGINE (BUILT-IN PYTHON SQLITE FALLBACK)
# --------------------------------------------------

def _build_engine():
    target_url = DATABASE_URL or SQLITE_FALLBACK_URL
    if not target_url.startswith("sqlite"):
        candidate = None
        try:
            candidate = create_engine(target_url, pool_pre_ping=True)
            with candidate.connect():
                pass
            return candidate
        except Exception as exc:
            _db_logger.warning(
                "External DB unavailable (%s); using built-in Python SQLite.", exc
            )
            if candidate is not None:
                candidate.dispose()

    return create_engine(
        SQLITE_FALLBACK_URL,
        connect_args={"check_same_thread": False},
        pool_pre_ping=True,
    )


engine = _build_engine()


# --------------------------------------------------
# 2. SESSION CONFIGURATION
# --------------------------------------------------

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


# --------------------------------------------------
# 3. BASE MODEL
# --------------------------------------------------

Base = declarative_base()


# --------------------------------------------------
# 4. UTC TIME HELPER
# --------------------------------------------------

def utc_now():
    return datetime.now(timezone.utc)


# --------------------------------------------------
# 5. USER TABLE
# --------------------------------------------------

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default="citizen", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    issues = relationship(
        "Issue",
        back_populates="reporter",
        cascade="all, delete-orphan",
    )


# --------------------------------------------------
# 6. ISSUE CATEGORY TABLE
# --------------------------------------------------

class IssueCategory(Base):
    __tablename__ = "issue_categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


# --------------------------------------------------
# 7. CIVIC ISSUE TABLE
# --------------------------------------------------

class Issue(Base):
    __tablename__ = "issues"

    id = Column(Integer, primary_key=True, index=True)
    tracking_id = Column(String(30), unique=True, nullable=False, index=True)
    reporter_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(100), default="Other", nullable=False)
    location = Column(String(300), nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    image_path = Column(String(500), nullable=True)
    status = Column(String(30), default="Submitted", nullable=False, index=True)
    priority = Column(String(30), default="Medium", nullable=False, index=True)

    ai_summary = Column(Text, nullable=True)
    ai_analysis = Column(Text, nullable=True)
    ai_suggested_department = Column(String(120), nullable=True)
    ai_confidence = Column(Float, nullable=True)

    assigned_department = Column(String(120), nullable=True)
    admin_note = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False, index=True)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)
    resolved_at = Column(DateTime(timezone=True), nullable=True)

    reporter = relationship("User", back_populates="issues")
    audit_logs = relationship(
        "AuditLog",
        back_populates="issue",
        cascade="all, delete-orphan",
    )


# --------------------------------------------------
# 8. AUDIT LOG TABLE
# --------------------------------------------------

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    issue_id = Column(Integer, ForeignKey("issues.id"), nullable=False, index=True)
    actor_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)
    old_value = Column(Text, nullable=True)
    new_value = Column(Text, nullable=True)
    note = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    issue = relationship("Issue", back_populates="audit_logs")
    actor = relationship("User")


# --------------------------------------------------
# 9. NOTIFICATION TABLE
# --------------------------------------------------

class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    issue_id = Column(Integer, ForeignKey("issues.id"), nullable=True, index=True)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    notification_type = Column(String(50), default="info", nullable=False)
    is_read = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    user = relationship("User")
    issue = relationship("Issue")


# --------------------------------------------------
# 10. DATABASE INDEXES
# --------------------------------------------------

Index("idx_issue_category_status", Issue.category, Issue.status)
Index("idx_issue_priority_created", Issue.priority, Issue.created_at)


# --------------------------------------------------
# 11. DATABASE INITIALIZATION & SEEDING
# --------------------------------------------------

def seed_categories():
    """Seed default issue categories if the table is empty."""
    db = SessionLocal()
    try:
        if db.query(IssueCategory).count() == 0:
            for name in ISSUE_CATEGORIES:
                db.add(IssueCategory(name=name, is_active=True))
            db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def init_db():
    """Create database tables and seed initial categories."""
    Base.metadata.create_all(bind=engine)
    seed_categories()


def get_db():
    """Yield a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def ensure_admin():
    """Create the configured initial administrator if environment credentials are set."""
    from config import ADMIN_NAME, ADMIN_EMAIL, ADMIN_PASSWORD
    from security import hash_password

    if not ADMIN_EMAIL or not ADMIN_PASSWORD:
        return

    db = SessionLocal()
    try:
        existing_admin = (
            db.query(User)
            .filter(User.email == ADMIN_EMAIL)
            .first()
        )

        if existing_admin:
            if existing_admin.role != "admin":
                existing_admin.role = "admin"
                db.commit()
            return

        admin = User(
            name=ADMIN_NAME,
            email=ADMIN_EMAIL,
            password_hash=hash_password(ADMIN_PASSWORD),
            role="admin",
            is_active=True,
        )
        db.add(admin)
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
