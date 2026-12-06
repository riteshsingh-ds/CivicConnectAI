"""
CivicConnect AI
Data Science & Civic Intelligence Analytics Dashboard

Provides measured statistics from database records using Python, Pandas, and Plotly,
clearly separated from AI-generated interpretations.
"""

import pandas as pd
import streamlit as st

from services.analytics_service import get_analytics_data
from services.issue_service import get_all_issues
from services.ai_service import generate_admin_briefing, AIServiceError
from ui.charts import render_analytics_dashboard


def _format_hours(hours):
    """Convert resolution hours into a readable duration."""
    if hours is None:
        return "Not available"
    hours = float(hours)
    if hours < 1:
        return f"{int(hours * 60)} minutes"
    if hours < 24:
        return f"{hours:.1f} hours"
    return f"{hours / 24:.1f} days"


def _render_kpis(summary, average_resolution):
    """Display key performance indicators from measured database records."""
    total = summary.get("total_issues", 0)
    resolved = summary.get("resolved_issues", 0)
    pending = summary.get("pending_issues", 0)
    critical = summary.get("critical_issues", 0)
    resolution_rate = summary.get("resolution_rate", 0.0)

    columns = st.columns(5)
    metrics = [
        ("Total Reports", total, "All recorded complaints"),
        ("Resolved", resolved, "Complaints marked resolved"),
        ("Pending", pending, "Submitted or in-progress complaints"),
        ("Critical", critical, "Critical-priority complaints"),
        ("Resolution Rate", f"{resolution_rate:.1f}%", "Resolved / total reports"),
    ]
    for column, (label, value, help_text) in zip(columns, metrics):
        with column:
            st.metric(label=label, value=value, help=help_text)

    st.caption("Average resolution time: " + _format_hours(average_resolution))


def _render_admin_performance(perf):
    """Display administrative performance indicators."""
    st.subheader("Administrative Performance Indicators (Measured)")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Mean Resolution Time", _format_hours(perf.get("average_resolution_hours")))
    with c2:
        st.metric("Median Resolution Time", _format_hours(perf.get("median_resolution_hours")))
    with c3:
        st.metric("Assigned Issues", perf.get("assigned_count", 0))
    with c4:
        st.metric("Unassigned Issues", perf.get("unassigned_count", 0))

    workload = perf.get("department_workload", {})
    if workload:
        st.markdown("**Department Workload**")
        df_dept = pd.DataFrame(
            [{"Department": dept, "Assigned Issues": count} for dept, count in workload.items()]
        )
        st.dataframe(df_dept, use_container_width=True, hide_index=True)


def _render_recurring_issues(recurring):
    """Display recurring location + category hotspots."""
    st.subheader("Recurring Issue Identification (Measured)")
    if not recurring:
        st.info("No recurring hotspots (2+ reports in the same location & category) detected yet.")
        return

    df_rec = pd.DataFrame(recurring).rename(
        columns={
            "location": "Location",
            "category": "Category",
            "total_reports": "Total Reports",
            "open_reports": "Open Reports",
        }
    )
    st.dataframe(df_rec, use_container_width=True, hide_index=True)


def _render_measured_vs_ai_insights(analytics, summary):
    """Clearly distinguish measured database statistics from AI interpretations."""
    st.subheader("Measured Statistics vs. AI-Generated Interpretation")

    col_measured, col_ai = st.columns(2)

    with col_measured:
        st.markdown("#### Measured Database Observations")
        category_data = analytics.get("category_distribution", {})
        priority_data = analytics.get("priority_distribution", {})
        status_data = analytics.get("status_distribution", {})

        if not any([category_data, priority_data, status_data]):
            st.info("Insights will appear after civic reports are submitted.")
        else:
            if category_data:
                top_cat = max(category_data, key=category_data.get)
                st.info(f"**Top Category:** {top_cat} ({category_data[top_cat]} reports)")
            if priority_data:
                top_pri = max(priority_data, key=priority_data.get)
                st.info(f"**Most Common Priority:** {top_pri} ({priority_data[top_pri]} reports)")
            submitted = status_data.get("Submitted", 0)
            in_progress = status_data.get("In Progress", 0)
            st.write(
                f"Currently **{submitted}** newly submitted and **{in_progress}** in-progress complaints."
            )

    with col_ai:
        st.markdown("#### Gemini AI Interpretation (Advisory)")
        if st.button("Generate AI Interpretation", key="analytics_ai_btn"):
            try:
                with st.spinner("Analyzing database statistics with Gemini..."):
                    recent = get_all_issues(limit=25)
                    briefing = generate_admin_briefing(summary, recent)
                st.session_state["analytics_ai_briefing"] = briefing
            except AIServiceError as exc:
                st.warning(str(exc))
            except Exception:
                st.error("Unable to generate AI interpretation.")

        briefing = st.session_state.get("analytics_ai_briefing")
        if briefing:
            st.success(briefing.get("executive_summary", ""))
            st.caption(f"Focus: {briefing.get('resource_focus', '')}")
        else:
            st.caption("Click 'Generate AI Interpretation' to synthesize operational insights via Gemini.")


def render(user):
    """Render analytics for authorized administrators."""
    if not user:
        st.warning("Please log in to view analytics.")
        return

    if user.get("role") != "admin":
        st.error(
            "Access denied. The Civic Intelligence Dashboard is available to administrators only."
        )
        return

    st.title("Civic Intelligence Dashboard")
    st.caption(
        "Measured reporting patterns, location hotspots, resolution times, and administrative performance."
    )

    if st.button("Refresh Analytics", use_container_width=False):
        st.rerun()

    try:
        analytics = get_analytics_data() or {}
    except Exception:
        st.error("Unable to calculate analytics. Please check the database connection.")
        return

    summary = analytics.get("summary", {})
    average_resolution = analytics.get("average_resolution_hours")

    st.divider()
    _render_kpis(summary, average_resolution)

    st.divider()
    render_analytics_dashboard(analytics)

    st.divider()
    _render_recurring_issues(analytics.get("recurring_issues", []))

    st.divider()
    _render_admin_performance(analytics.get("admin_performance", {}))

    st.divider()
    _render_measured_vs_ai_insights(analytics, summary)

    st.divider()
    st.caption(
        "All statistics above are computed directly from CivicConnect AI database records using Pandas. "
        "AI interpretations are clearly labeled as advisory."
    )
