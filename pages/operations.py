"""
CivicConnect AI
Operations Center

Admin-only complaint management, AI briefing, category management,
and export dashboard.
"""

from pathlib import Path

import pandas as pd
import streamlit as st

from config import (
    ISSUE_STATUSES,
    ISSUE_PRIORITIES,
)
from services.issue_service import (
    get_all_issues,
    get_active_category_names,
    get_issue_categories,
    add_issue_category,
    toggle_issue_category,
    update_issue_status,
    get_issue_audit_history,
)
from services.analytics_service import get_analytics_summary
from services.ai_service import generate_admin_briefing, AIServiceError
from services.notification_service import notify_issue_status_change
from services.export_service import (
    export_issues_csv,
    export_issues_excel,
    export_issues_pdf,
)

DEPARTMENTS = [
    "Road Maintenance",
    "Sanitation Department",
    "Water Supply Department",
    "Electrical Department",
    "Drainage Department",
    "Public Safety Department",
    "General Administration",
]


def _format_date(value):
    """Format timestamps for display."""
    if not value:
        return "—"
    if hasattr(value, "strftime"):
        return value.strftime("%d %b %Y, %I:%M %p")
    return str(value)


def _load_issues():
    """Load current issue records."""
    try:
        return get_all_issues(limit=1000) or []
    except Exception:
        st.error("Unable to load civic issue records.")
        return None


def _render_metrics(issues):
    """Display operational metrics."""
    total = len(issues)
    submitted = sum(issue.get("status") == "Submitted" for issue in issues)
    in_progress = sum(issue.get("status") == "In Progress" for issue in issues)
    resolved = sum(issue.get("status") == "Resolved" for issue in issues)
    critical = sum(issue.get("priority") == "Critical" for issue in issues)

    columns = st.columns(5)
    metrics = [
        ("Total Issues", total),
        ("Submitted", submitted),
        ("In Progress", in_progress),
        ("Resolved", resolved),
        ("Critical", critical),
    ]
    for column, (label, value) in zip(columns, metrics):
        with column:
            st.metric(label, value)


def _render_ai_briefing(issues):
    """Generate and display an executive Gemini AI briefing from real DB records."""
    st.subheader("Gemini AI Executive Briefing")
    st.caption(
        "Generates an operational briefing strictly from measured database records. "
        "AI recommendations require human review."
    )

    if st.button("Generate AI Briefing", type="primary", key="ops_generate_briefing"):
        if not issues:
            st.info("No database complaints available to analyze.")
        else:
            try:
                with st.spinner("Generating briefing from live database records..."):
                    summary_stats = get_analytics_summary()
                    briefing = generate_admin_briefing(summary_stats, issues)
                st.session_state["admin_ai_briefing"] = briefing
            except AIServiceError as exc:
                st.warning(str(exc))
            except Exception:
                st.error("Unable to generate AI briefing right now.")

    briefing = st.session_state.get("admin_ai_briefing")
    if briefing:
        with st.container(border=True):
            st.markdown("**AI-Generated Executive Summary (Advisory)**")
            st.info(briefing.get("executive_summary", ""))

            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown("**Key Operational Risks**")
                for risk in briefing.get("key_risks", []):
                    st.markdown(f"- {risk}")
            with col_b:
                st.markdown("**Recommended Actions**")
                for action in briefing.get("recommended_actions", []):
                    st.markdown(f"- {action}")

            st.markdown("**Resource Focus**")
            st.write(briefing.get("resource_focus", ""))


def _render_filters(issues):
    """Render search and filtering controls."""
    st.subheader("Issue Explorer")
    categories = get_active_category_names()

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        search = st.text_input("Search", placeholder="Title, tracking ID or location")
    with col2:
        status = st.selectbox("Status", ["All"] + ISSUE_STATUSES)
    with col3:
        category = st.selectbox("Category", ["All"] + categories)
    with col4:
        priority = st.selectbox("Priority", ["All"] + ISSUE_PRIORITIES)

    filtered = issues
    if search.strip():
        query = search.strip().lower()
        filtered = [
            issue for issue in filtered
            if any(
                query in str(issue.get(field) or "").lower()
                for field in ["tracking_id", "title", "location"]
            )
        ]

    if status != "All":
        filtered = [issue for issue in filtered if issue.get("status") == status]

    if category != "All":
        filtered = [issue for issue in filtered if issue.get("category") == category]

    if priority != "All":
        filtered = [issue for issue in filtered if issue.get("priority") == priority]

    return filtered


def _render_issue_table(issues):
    """Display a compact operations table."""
    st.subheader("Complaint Records")
    if not issues:
        st.info("No complaints match the selected filters.")
        return

    rows = [
        {
            "Tracking ID": issue.get("tracking_id"),
            "Title": issue.get("title"),
            "Category": issue.get("category"),
            "Priority": issue.get("priority"),
            "Status": issue.get("status"),
            "Location": issue.get("location"),
            "Department": issue.get("assigned_department") or "Unassigned",
            "Reported": _format_date(issue.get("created_at")),
        }
        for issue in issues
    ]
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


def _render_issue_details(issues, admin_user):
    """Allow administrators to inspect evidence, AI suggestions, and update complaints."""
    st.subheader("Complaint Review & Decision")

    if not issues:
        st.info("No complaints are available for review.")
        return

    issue_options = {
        f"{issue.get('tracking_id')} — {issue.get('title')}": issue
        for issue in issues
    }
    selected_label = st.selectbox(
        "Select a complaint",
        list(issue_options.keys()),
        key="operations_selected_issue",
    )
    issue = issue_options[selected_label]

    with st.container(border=True):
        st.markdown(f"### {issue.get('title', 'Untitled issue')}")
        st.code(issue.get("tracking_id", "Unavailable"), language=None)

        col1, col2, col3 = st.columns(3)
        with col1:
            st.caption("STATUS")
            st.write(issue.get("status", "Unknown"))
        with col2:
            st.caption("PRIORITY")
            st.write(issue.get("priority", "Unknown"))
        with col3:
            st.caption("CATEGORY")
            st.write(issue.get("category", "Unknown"))

        st.markdown("**Citizen Description**")
        st.write(issue.get("description") or "No description provided.")

        st.markdown("**Reported Location**")
        st.write(issue.get("location") or "Not provided")

        st.markdown("**Reported At**")
        st.write(_format_date(issue.get("created_at")))

        image_path = issue.get("image_path")
        if image_path and Path(image_path).is_file():
            with st.expander("Inspect Uploaded Evidence", expanded=True):
                st.image(
                    image_path,
                    caption=f"Evidence for {issue.get('tracking_id')}",
                    use_container_width=True,
                )

        if issue.get("ai_summary"):
            st.markdown("**Gemini AI Summary (Advisory)**")
            st.info(issue["ai_summary"])

        if issue.get("ai_suggested_department"):
            st.markdown("**AI Suggested Department**")
            st.write(issue["ai_suggested_department"])

        if issue.get("ai_analysis"):
            with st.expander("View Full Gemini AI Analysis"):
                st.json(issue["ai_analysis"])

        if issue.get("latitude") is not None and issue.get("longitude") is not None:
            st.markdown("**Coordinates**")
            st.write(f"{issue['latitude']}, {issue['longitude']}")

        st.markdown("**Current Department**")
        st.write(issue.get("assigned_department") or "Not assigned")

        st.markdown("**Previous Administrator Note**")
        st.write(issue.get("admin_note") or "No note available")

        st.markdown("---")
        st.markdown("### Review and Update (Human Decision)")

        with st.form(f"update_issue_{issue['id']}", clear_on_submit=False):
            current_status = issue.get("status", "Submitted")
            status_index = (
                ISSUE_STATUSES.index(current_status)
                if current_status in ISSUE_STATUSES
                else 0
            )
            new_status = st.selectbox("Update Status", ISSUE_STATUSES, index=status_index)

            current_priority = issue.get("priority", "Medium")
            priority_index = (
                ISSUE_PRIORITIES.index(current_priority)
                if current_priority in ISSUE_PRIORITIES
                else 1
            )
            new_priority = st.selectbox(
                "Approve or Modify Priority",
                ISSUE_PRIORITIES,
                index=priority_index,
            )

            current_department = issue.get("assigned_department") or ""
            department_options = ["Unassigned"] + DEPARTMENTS
            if current_department and current_department not in department_options:
                department_options.append(current_department)
            department_index = (
                department_options.index(current_department)
                if current_department in department_options
                else 0
            )
            department = st.selectbox(
                "Assign Department",
                department_options,
                index=department_index,
            )

            admin_note = st.text_area(
                "Administrator Note",
                placeholder="Enter an official update for the citizen...",
                max_chars=1500,
            )

            confirmed = st.checkbox(
                "I have reviewed this complaint and confirm this administrative update."
            )

            update_clicked = st.form_submit_button(
                "Save Administrative Update",
                type="primary",
                use_container_width=True,
            )

        if update_clicked:
            if not confirmed:
                st.error("Please confirm the administrative update.")
                return

            try:
                assigned_department = None if department == "Unassigned" else department
                updated = update_issue_status(
                    issue_id=issue["id"],
                    actor_id=admin_user["id"],
                    new_status=new_status,
                    admin_note=admin_note.strip(),
                    assigned_department=assigned_department,
                    new_priority=new_priority,
                )
                if not updated:
                    st.error("The complaint could not be updated.")
                    return

                try:
                    notify_issue_status_change(issue["id"])
                except Exception:
                    st.warning(
                        "The complaint was updated, but its notification could not be created."
                    )

                st.success("Complaint updated successfully.")
                st.rerun()

            except PermissionError as exc:
                st.error(str(exc))
            except ValueError as exc:
                st.error(str(exc))
            except Exception:
                st.error(
                    "Unable to update this complaint. Please verify the inputs and try again."
                )

        with st.expander("Administrative Audit History"):
            try:
                history = get_issue_audit_history(issue["id"])
                if not history:
                    st.info("No audit history available.")
                else:
                    for event in history:
                        st.markdown(f"**{event.get('action', 'Administrative action')}**")
                        st.caption(_format_date(event.get("created_at")))
                        if event.get("old_value") or event.get("new_value"):
                            st.write(
                                f"{event.get('old_value') or '—'} → {event.get('new_value') or '—'}"
                            )
                        if event.get("note"):
                            st.write(event["note"])
                        st.divider()
            except Exception:
                st.warning("Unable to load audit history.")


def _render_category_management(admin_user):
    """Allow administrators to add and toggle issue categories."""
    st.subheader("Manage Issue Categories")

    with st.expander("Add or Toggle Issue Categories", expanded=False):
        with st.form("add_category_form", clear_on_submit=True):
            new_category = st.text_input(
                "New Category Name",
                placeholder="Example: Noise Pollution",
                max_chars=100,
            )
            add_btn = st.form_submit_button("Add Category", type="primary")

        if add_btn:
            try:
                add_issue_category(admin_user["id"], new_category)
                st.success(f"Category '{new_category.strip()}' added.")
                st.rerun()
            except Exception as exc:
                st.error(str(exc))

        st.markdown("**Existing Categories**")
        categories = get_issue_categories(active_only=False)
        for cat in categories:
            c1, c2, c3 = st.columns([3, 1, 1])
            with c1:
                st.write(cat["name"])
            with c2:
                st.caption("Active" if cat["is_active"] else "Inactive")
            with c3:
                btn_label = "Disable" if cat["is_active"] else "Enable"
                if st.button(btn_label, key=f"toggle_cat_{cat['id']}"):
                    try:
                        toggle_issue_category(
                            admin_user["id"],
                            cat["id"],
                            not cat["is_active"],
                        )
                        st.rerun()
                    except Exception as exc:
                        st.error(str(exc))


def _render_exports(issues):
    """Provide administrator-only export options."""
    st.subheader("Export Operations Data")
    if not issues:
        st.info("There are no records available to export.")
        return

    col1, col2, col3 = st.columns(3)
    with col1:
        st.download_button(
            "Download CSV",
            data=export_issues_csv(issues),
            file_name="civicconnect_issues.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with col2:
        st.download_button(
            "Download Excel",
            data=export_issues_excel(issues),
            file_name="civicconnect_issues.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
    with col3:
        st.download_button(
            "Download PDF",
            data=export_issues_pdf(issues),
            file_name="civicconnect_issues.pdf",
            mime="application/pdf",
            use_container_width=True,
        )


def render(user):
    """Render the administrator-only operations center."""
    if not user or user.get("role") != "admin":
        st.error("Access denied. Administrator privileges are required.")
        return

    st.title("Operations Center")
    st.caption("Review, manage, and monitor civic issue reports with human-in-the-loop AI.")
    st.warning(
        "Administrative actions are recorded in the audit history. "
        "Review each complaint before changing its status or priority."
    )

    issues = _load_issues()
    if issues is None:
        return

    _render_metrics(issues)
    st.divider()

    _render_ai_briefing(issues)
    st.divider()

    filtered_issues = _render_filters(issues)
    st.caption(f"Showing {len(filtered_issues)} of {len(issues)} records.")

    _render_issue_table(filtered_issues)
    st.divider()

    _render_issue_details(filtered_issues, user)
    st.divider()

    _render_category_management(user)
    st.divider()

    _render_exports(filtered_issues)
    st.divider()

    st.caption(
        "CivicConnect AI | Responsible administration and transparent civic service management."
    )
