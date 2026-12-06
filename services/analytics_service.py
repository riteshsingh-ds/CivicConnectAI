"""
CivicConnect AI
Data Science & Analytics Service

Computes measured civic statistics from actual database records
using Python and Pandas. Never fabricates metrics.
"""

from datetime import datetime, timedelta, timezone
import pandas as pd

from database import SessionLocal, Issue


def _load_issues_dataframe() -> pd.DataFrame:
    """Load all issues from the database into a Pandas DataFrame."""
    db = SessionLocal()
    try:
        issues = db.query(Issue).all()
        if not issues:
            return pd.DataFrame(
                columns=[
                    "id",
                    "tracking_id",
                    "category",
                    "priority",
                    "status",
                    "location",
                    "assigned_department",
                    "created_at",
                    "resolved_at",
                ]
            )

        rows = [
            {
                "id": issue.id,
                "tracking_id": issue.tracking_id,
                "category": issue.category or "Other",
                "priority": issue.priority or "Medium",
                "status": issue.status or "Submitted",
                "location": (issue.location or "Unspecified").strip(),
                "assigned_department": issue.assigned_department or "Unassigned",
                "created_at": issue.created_at,
                "resolved_at": issue.resolved_at,
            }
            for issue in issues
        ]
        df = pd.DataFrame(rows)
        df["created_at"] = pd.to_datetime(df["created_at"], utc=True, errors="coerce")
        df["resolved_at"] = pd.to_datetime(df["resolved_at"], utc=True, errors="coerce")
        return df
    finally:
        db.close()


def get_analytics_summary() -> dict:
    """Calculate the main dashboard KPIs from database records."""
    df = _load_issues_dataframe()
    total = int(len(df))

    if total == 0:
        return {
            "total_issues": 0,
            "resolved_issues": 0,
            "in_progress_issues": 0,
            "submitted_issues": 0,
            "rejected_issues": 0,
            "pending_issues": 0,
            "critical_issues": 0,
            "resolution_rate": 0.0,
        }

    resolved = int((df["status"] == "Resolved").sum())
    in_progress = int((df["status"] == "In Progress").sum())
    submitted = int((df["status"] == "Submitted").sum())
    rejected = int((df["status"] == "Rejected").sum())
    pending = submitted + in_progress
    critical = int((df["priority"] == "Critical").sum())
    resolution_rate = round((resolved / total) * 100, 2)

    return {
        "total_issues": total,
        "resolved_issues": resolved,
        "in_progress_issues": in_progress,
        "submitted_issues": submitted,
        "rejected_issues": rejected,
        "pending_issues": pending,
        "critical_issues": critical,
        "resolution_rate": resolution_rate,
    }


def get_category_distribution() -> dict:
    """Calculate complaint counts per category."""
    df = _load_issues_dataframe()
    if df.empty:
        return {}
    return df["category"].value_counts().to_dict()


def get_priority_distribution() -> dict:
    """Calculate complaint counts per priority."""
    df = _load_issues_dataframe()
    if df.empty:
        return {}
    return df["priority"].value_counts().to_dict()


def get_status_distribution() -> dict:
    """Calculate complaint counts per status."""
    df = _load_issues_dataframe()
    if df.empty:
        return {}
    return df["status"].value_counts().to_dict()


def get_location_distribution(limit: int = 10) -> dict:
    """Return top reported locations by complaint count."""
    df = _load_issues_dataframe()
    if df.empty:
        return {}
    return df["location"].value_counts().head(limit).to_dict()


def get_daily_issue_trend(days: int = 14) -> dict:
    """Return daily complaint counts as {YYYY-MM-DD: count} for the past N days."""
    days = max(1, min(int(days), 365))
    df = _load_issues_dataframe()

    today = datetime.now(timezone.utc).date()
    date_keys = [(today - timedelta(days=offset)).isoformat() for offset in range(days - 1, -1, -1)]
    trend = {key: 0 for key in date_keys}

    if not df.empty:
        valid_dates = df["created_at"].dropna().dt.strftime("%Y-%m-%d")
        counts = valid_dates.value_counts().to_dict()
        for key in trend:
            trend[key] = int(counts.get(key, 0))

    return trend


def get_monthly_issue_trend() -> dict:
    """Return monthly complaint counts as {YYYY-MM: count}."""
    df = _load_issues_dataframe()
    if df.empty:
        return {}
    months = df["created_at"].dropna().dt.strftime("%Y-%m")
    if months.empty:
        return {}
    counts = months.value_counts().sort_index()
    return {str(k): int(v) for k, v in counts.items()}


def get_recurring_issues(min_count: int = 2) -> list[dict]:
    """Identify recurring location + category hotspots (>= min_count reports)."""
    df = _load_issues_dataframe()
    if df.empty:
        return []

    df["location_norm"] = df["location"].str.strip().str.lower()
    grouped = (
        df.groupby(["location_norm", "category"], as_index=False)
        .agg(
            location=("location", "first"),
            total_reports=("id", "count"),
            open_reports=("status", lambda s: int(s.isin(["Submitted", "In Progress"]).sum())),
        )
    )
    recurring = grouped[grouped["total_reports"] >= min_count].sort_values(
        by=["total_reports", "open_reports"],
        ascending=False,
    )

    return [
        {
            "location": row["location"],
            "category": row["category"],
            "total_reports": int(row["total_reports"]),
            "open_reports": int(row["open_reports"]),
        }
        for _, row in recurring.head(15).iterrows()
    ]


def get_average_resolution_hours() -> float | None:
    """Calculate mean resolution time in hours for resolved issues."""
    df = _load_issues_dataframe()
    if df.empty:
        return None

    resolved = df[
        (df["status"] == "Resolved")
        & df["created_at"].notna()
        & df["resolved_at"].notna()
    ].copy()

    if resolved.empty:
        return None

    durations = (resolved["resolved_at"] - resolved["created_at"]).dt.total_seconds() / 3600.0
    durations = durations[durations >= 0]
    if durations.empty:
        return None

    return round(float(durations.mean()), 2)


def get_admin_performance() -> dict:
    """Compute administrative performance indicators from actual records."""
    df = _load_issues_dataframe()
    summary = get_analytics_summary()

    if df.empty:
        return {
            "average_resolution_hours": None,
            "median_resolution_hours": None,
            "resolution_rate": 0.0,
            "assigned_count": 0,
            "unassigned_count": 0,
            "department_workload": {},
        }

    resolved = df[
        (df["status"] == "Resolved")
        & df["created_at"].notna()
        & df["resolved_at"].notna()
    ].copy()

    avg_hours = None
    median_hours = None
    if not resolved.empty:
        durations = (resolved["resolved_at"] - resolved["created_at"]).dt.total_seconds() / 3600.0
        durations = durations[durations >= 0]
        if not durations.empty:
            avg_hours = round(float(durations.mean()), 2)
            median_hours = round(float(durations.median()), 2)

    assigned_count = int((df["assigned_department"] != "Unassigned").sum())
    unassigned_count = int((df["assigned_department"] == "Unassigned").sum())
    dept_workload = df[df["assigned_department"] != "Unassigned"]["assigned_department"].value_counts().to_dict()

    return {
        "average_resolution_hours": avg_hours,
        "median_resolution_hours": median_hours,
        "resolution_rate": summary["resolution_rate"],
        "assigned_count": assigned_count,
        "unassigned_count": unassigned_count,
        "department_workload": dept_workload,
    }


def get_analytics_data() -> dict:
    """Collect all analytics into one dashboard-ready dictionary."""
    return {
        "summary": get_analytics_summary(),
        "category_distribution": get_category_distribution(),
        "priority_distribution": get_priority_distribution(),
        "status_distribution": get_status_distribution(),
        "location_distribution": get_location_distribution(),
        "daily_trend": get_daily_issue_trend(14),
        "monthly_trend": get_monthly_issue_trend(),
        "recurring_issues": get_recurring_issues(),
        "admin_performance": get_admin_performance(),
        "average_resolution_hours": get_average_resolution_hours(),
    }
