"""
CivicConnect AI
My Reports Page

Allows citizens to view, track, inspect evidence, and download reports
for their own civic complaints.
"""

from pathlib import Path

import pandas as pd
import streamlit as st

from services.issue_service import (
    get_user_issues,
    get_issue_audit_history,
)
from services.export_service import export_single_issue_pdf


def _format_date(value):
    """Format a database timestamp for display."""
    if not value:
        return "Not available"
    if hasattr(value, "strftime"):
        return value.strftime("%d %b %Y, %I:%M %p")
    return str(value)


def _status_color(status):
    """Return a status color."""
    colors = {
        "Submitted": "blue",
        "In Progress": "orange",
        "Resolved": "green",
        "Rejected": "red",
    }
    return colors.get(status, "gray")


def _render_status(status):
    """Display a readable status badge."""
    color = _status_color(status)
    st.markdown(f":{color}[**{status}**]")


def _render_issue_card(issue):
    """Render the details of one citizen complaint."""
    tracking_id = issue.get("tracking_id", "Unavailable")
    title = issue.get("title", "Untitled issue")
    status = issue.get("status", "Unknown")
    priority = issue.get("priority", "Not assigned")

    with st.container(border=True):
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown(f"### {title}")
            st.caption(f"Tracking ID: {tracking_id}")
        with col2:
            _render_status(status)

        st.divider()

        info1, info2, info3 = st.columns(3)
        with info1:
            st.caption("CATEGORY")
            st.write(issue.get("category") or "Not assigned")
        with info2:
            st.caption("PRIORITY")
            st.write(priority)
        with info3:
            st.caption("REPORTED")
            st.write(_format_date(issue.get("created_at")))

        st.markdown("**Location**")
        st.write(issue.get("location") or "Not provided")

        st.markdown("**Description**")
        st.write(issue.get("description") or "No description available.")

        if issue.get("ai_summary"):
            st.markdown("**Gemini AI Summary**")
            st.info(issue["ai_summary"])

        if issue.get("admin_note"):
            st.markdown("**Administrator Update**")
            st.success(issue["admin_note"])

        if issue.get("assigned_department"):
            st.markdown("**Assigned Department**")
            st.write(issue["assigned_department"])

        if issue.get("resolved_at"):
            st.markdown("**Resolved At**")
            st.write(_format_date(issue["resolved_at"]))

        image_path = issue.get("image_path")
        if image_path and Path(image_path).is_file():
            with st.expander("View Submitted Photo Evidence"):
                st.image(image_path, caption=f"Evidence for {tracking_id}", use_container_width=True)

        # Individual complaint PDF download
        try:
            pdf_bytes = export_single_issue_pdf(issue)
            st.download_button(
                label="Download Complaint Report (PDF)",
                data=pdf_bytes,
                file_name=f"{tracking_id}_report.pdf",
                mime="application/pdf",
                key=f"pdf_{issue['id']}",
            )
        except Exception:
            pass

        with st.expander("View Status History"):
            try:
                history = get_issue_audit_history(issue["id"])
                if not history:
                    st.info("No status history is available yet.")
                else:
                    for event in history:
                        st.markdown(f"**{event.get('action', 'Update')}**")
                        st.caption(_format_date(event.get("created_at")))
                        if event.get("old_value") or event.get("new_value"):
                            st.write(
                                f"{event.get('old_value') or '—'} → {event.get('new_value') or '—'}"
                            )
                        if event.get("note"):
                            st.write(event["note"])
                        st.divider()
            except Exception:
                st.warning("Unable to load status history.")


def _render_summary(issues):
    """Display report summary metrics."""
    total = len(issues)
    resolved = sum(issue.get("status") == "Resolved" for issue in issues)
    pending = sum(issue.get("status") in ("Submitted", "In Progress") for issue in issues)
    rejected = sum(issue.get("status") == "Rejected" for issue in issues)

    columns = st.columns(4)
    metrics = [
        ("Total Reports", total),
        ("Resolved", resolved),
        ("Pending", pending),
        ("Rejected", rejected),
    ]
    for column, (label, value) in zip(columns, metrics):
        with column:
            st.metric(label, value)


def render(user):
    """Render the logged-in citizen's reports."""
    if not user:
        st.warning("Please log in to view your reports.")
        return

    st.title("My Reports")
    st.caption("Track your civic complaints, inspect updates, and download official reports.")

    try:
        issues = get_user_issues(user["id"]) or []
    except Exception:
        st.error("Unable to retrieve your reports. Please try again.")
        return

    _render_summary(issues)
    st.divider()

    if not issues:
        st.info("You haven't submitted any civic reports yet.")
        if st.button("Report Your First Issue", type="primary"):
            st.session_state["selected_page"] = "Report an Issue"
            st.rerun()
        return

    st.subheader("Find a Report")
    filter_col1, filter_col2 = st.columns(2)
    with filter_col1:
        search = st.text_input(
            "Search by title or tracking ID",
            placeholder="Example: CC-123456",
        )
    with filter_col2:
        selected_status = st.selectbox(
            "Filter by Status",
            ["All", "Submitted", "In Progress", "Resolved", "Rejected"],
        )

    filtered_issues = issues
    if search.strip():
        query = search.strip().lower()
        filtered_issues = [
            issue for issue in filtered_issues
            if query in str(issue.get("title", "")).lower()
            or query in str(issue.get("tracking_id", "")).lower()
        ]

    if selected_status != "All":
        filtered_issues = [
            issue for issue in filtered_issues
            if issue.get("status") == selected_status
        ]

    st.caption(f"Showing {len(filtered_issues)} of {len(issues)} reports")

    if not filtered_issues:
        st.warning("No reports match your search or selected filter.")
        return

    filtered_issues = sorted(
        filtered_issues,
        key=lambda issue: str(issue.get("created_at") or ""),
        reverse=True,
    )

    for issue in filtered_issues:
        _render_issue_card(issue)

    st.divider()
    st.subheader("Export All Filtered Reports")

    export_rows = [
        {
            "Tracking ID": issue.get("tracking_id"),
            "Title": issue.get("title"),
            "Category": issue.get("category"),
            "Priority": issue.get("priority"),
            "Status": issue.get("status"),
            "Location": issue.get("location"),
            "Reported At": _format_date(issue.get("created_at")),
        }
        for issue in filtered_issues
    ]

    export_df = pd.DataFrame(export_rows)
    st.download_button(
        label="Download My Reports (CSV)",
        data=export_df.to_csv(index=False).encode("utf-8-sig"),
        file_name="my_civic_reports.csv",
        mime="text/csv",
        use_container_width=True,
    )
