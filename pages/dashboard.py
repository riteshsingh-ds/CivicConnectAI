"""
CivicConnect AI
Main Dashboard

Citizen dashboard and administrator overview.
"""

from collections import Counter

import pandas as pd
import streamlit as st

from config import APP_NAME
from services.issue_service import get_user_issues, get_all_issues


def _get_value(issue, key, default="—"):
    """Safely read a field from an issue dictionary."""
    value = issue.get(key, default)
    return default if value is None or value == "" else value


def _format_date(value):
    """Format issue timestamps for dashboard display."""
    if not value or value == "—":
        return "—"
    if hasattr(value, "strftime"):
        return value.strftime("%d %b %Y")
    return str(value)[:10]


def _render_metric(label, value, help_text):
    """Render a consistent dashboard metric."""
    st.metric(label=label, value=value, help=help_text)


def _render_status_overview(issues):
    """Display status counts calculated from actual issue records."""
    st.subheader("Issue Status Overview")
    counts = Counter(str(issue.get("status", "Unknown")) for issue in issues)
    statuses = ["Submitted", "In Progress", "Resolved", "Rejected"]
    columns = st.columns(4)

    for column, status in zip(columns, statuses):
        with column:
            _render_metric(
                status,
                counts.get(status, 0),
                f"Number of issues currently marked {status}",
            )


def _render_recent_issues(issues):
    """Display the latest reported issues."""
    st.subheader("Recent Reports")

    if not issues:
        st.info(
            "No issues have been reported yet. "
            "Use the Report an Issue page to submit the first report."
        )
        return

    sorted_issues = sorted(
        issues,
        key=lambda item: str(item.get("created_at") or ""),
        reverse=True,
    )
    recent = sorted_issues[:8]

    rows = [
        {
            "Tracking ID": _get_value(issue, "tracking_id"),
            "Title": _get_value(issue, "title"),
            "Category": _get_value(issue, "category"),
            "Priority": _get_value(issue, "priority"),
            "Status": _get_value(issue, "status"),
            "Reported": _format_date(issue.get("created_at")),
        }
        for issue in recent
    ]

    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


def _render_quick_actions(role: str):
    """Provide working navigation shortcuts."""
    st.subheader("Quick Actions")

    cols = st.columns(4 if role == "admin" else 3)

    with cols[0]:
        if st.button("＋ Report an Issue", use_container_width=True, type="primary"):
            st.session_state["selected_page"] = "Report an Issue"
            st.rerun()

    with cols[1]:
        if st.button("📋 My Reports", use_container_width=True):
            st.session_state["selected_page"] = "My Reports"
            st.rerun()

    with cols[2]:
        if st.button("🗺️ Civic Map", use_container_width=True):
            st.session_state["selected_page"] = "Civic Map"
            st.rerun()

    if role == "admin":
        with cols[3]:
            if st.button("⚙️ Operations Center", use_container_width=True):
                st.session_state["selected_page"] = "Operations Center"
                st.rerun()


def render(user):
    """Render the dashboard for the logged-in user."""
    if not user:
        st.warning("Please log in to access the dashboard.")
        return

    user_id = user.get("id")
    role = user.get("role", "citizen")
    name = user.get("name", "Citizen")

    st.title("Overview")
    st.caption(
        f"Welcome back, {name}. Here is your live civic issue reporting overview."
    )

    st.divider()

    try:
        if role == "admin":
            issues = get_all_issues(limit=500) or []
            page_label = "Administration Overview"
        else:
            issues = get_user_issues(user_id) or []
            page_label = "My Civic Activity"
    except Exception as error:
        st.error("Unable to load dashboard data.")
        st.caption(f"Details: {error}")
        return

    st.subheader(page_label)

    total_issues = len(issues)
    resolved_count = sum(1 for issue in issues if issue.get("status") == "Resolved")
    pending_count = sum(
        1 for issue in issues if issue.get("status") in ("Submitted", "In Progress")
    )
    critical_count = sum(1 for issue in issues if issue.get("priority") == "Critical")

    metric_columns = st.columns(4)
    with metric_columns[0]:
        _render_metric("Total Reports", total_issues, "Total reports visible to your account")
    with metric_columns[1]:
        _render_metric("Resolved", resolved_count, "Issues marked as resolved")
    with metric_columns[2]:
        _render_metric("Pending / In Progress", pending_count, "Issues awaiting completion")
    with metric_columns[3]:
        _render_metric("Critical Priority", critical_count, "Reports classified as critical")

    st.divider()
    _render_status_overview(issues)
    st.divider()
    _render_recent_issues(issues)
    st.divider()
    _render_quick_actions(role)
    st.divider()

    st.caption(f"{APP_NAME} | Transparent reporting. Responsible civic action.")
