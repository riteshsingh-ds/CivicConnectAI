
"""
CivicConnect AI
About Project Page
"""

import streamlit as st

from config import (
    APP_NAME,
    APP_VERSION,
    HACKATHON_NAME,
)


def _render_hero():
    """Display project introduction."""

    st.title("About CivicConnect AI")

    st.subheader(
        "Turning civic complaints into actionable intelligence."
    )

    st.write(
        "CivicConnect AI is an AI-powered civic issue reporting and "
        "management platform designed to improve communication between "
        "citizens and civic authorities."
    )

    st.write(
        "Citizens can report local problems such as damaged roads, "
        "overflowing garbage bins, water leakage, drainage failures, "
        "and broken streetlights. Gemini AI analyzes each report and "
        "suggests a category, priority, summary, and responsible department."
    )


def _render_problem():
    """Explain the real-world problem."""

    st.subheader("The Problem We Address")

    problems = [
        (
            "Fragmented Reporting",
            "Citizens may not know where or how to report local problems.",
        ),
        (
            "Slow Prioritization",
            "Urgent civic issues can be difficult to identify quickly.",
        ),
        (
            "Limited Transparency",
            "Citizens may not receive clear updates about their complaints.",
        ),
        (
            "Manual Workload",
            "Authorities often need to manually classify and organize reports.",
        ),
    ]

    for title, description in problems:
        with st.container(border=True):
            st.markdown(f"**{title}**")
            st.write(description)


def _render_solution():
    """Explain the proposed solution."""

    st.subheader("Our Solution")

    solution_steps = [
        (
            "01",
            "Citizen Reporting",
            "Citizens submit a complaint with a description, location, "
            "and optional photo evidence.",
        ),
        (
            "02",
            "Gemini AI Analysis",
            "Gemini suggests issue classification, priority, summary, "
            "and a responsible department.",
        ),
        (
            "03",
            "Human Review",
            "Authorized administrators review reports and make "
            "official decisions.",
        ),
        (
            "04",
            "Status Tracking",
            "Citizens can monitor whether their reports are submitted, "
            "in progress, resolved, or rejected.",
        ),
        (
            "05",
            "Data Intelligence",
            "Analytics help administrators understand reporting patterns "
            "and operational workload.",
        ),
    ]

    for number, title, description in solution_steps:
        with st.container(border=True):
            st.markdown(f"### {number} · {title}")
            st.write(description)


def _render_ai_section():
    """Explain meaningful Gemini integration."""

    st.subheader("Powered by Google Gemini")

    st.write(
        "Gemini AI is integrated into the complaint processing workflow. "
        "It analyzes citizen-provided text and produces structured "
        "recommendations for administrative review."
    )

    capabilities = [
        "Issue category suggestions",
        "Priority recommendations",
        "Short complaint summaries",
        "Suggested responsible departments",
        "Safety-related flags for human attention",
    ]

    for capability in capabilities:
        st.markdown(f"- {capability}")

    st.info(
        "Gemini outputs are recommendations, not official decisions. "
        "Administrators remain responsible for validating classifications, "
        "priorities, assignments, and resolution status."
    )


def _render_technology_stack():
    """Show the technologies used in the application."""

    st.subheader("Technology Stack")

    technologies = [
        ("Python", "Core application logic"),
        ("Streamlit", "Interactive web application"),
        ("Google Gemini API", "AI-powered complaint analysis"),
        ("SQLAlchemy", "Database models and ORM"),
        ("SQLite", "Development database"),
        ("Plotly", "Interactive analytics visualizations"),
        ("Pandas", "Data processing and reporting"),
        ("ReportLab", "PDF report generation"),
        ("Pillow", "Image validation and processing"),
    ]

    columns = st.columns(2)

    for index, (technology, purpose) in enumerate(technologies):
        with columns[index % 2]:
            with st.container(border=True):
                st.markdown(f"**{technology}**")
                st.caption(purpose)


def _render_responsible_ai():
    """Describe safety, privacy, and responsible AI practices."""

    st.subheader("Responsible AI and Privacy")

    principles = [
        (
            "Human Oversight",
            "AI suggestions do not automatically determine official outcomes.",
        ),
        (
            "Data Minimization",
            "The platform should collect only information needed to process "
            "and manage civic reports.",
        ),
        (
            "Secure Authentication",
            "Accounts use password hashing and role-based access checks.",
        ),
        (
            "Transparent Decisions",
            "Administrative status changes are recorded in audit history.",
        ),
        (
            "Honest AI Fallback",
            "Reports can still be saved when Gemini analysis is unavailable.",
        ),
        (
            "Location Awareness",
            "Submitted coordinates represent user-provided locations and "
            "are not independently verified.",
        ),
    ]

    for title, description in principles:
        with st.container(border=True):
            st.markdown(f"**{title}**")
            st.write(description)


def _render_project_information():
    """Display project and hackathon information."""

    st.subheader("Project Information")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Application Version", APP_VERSION)

    with col2:
        st.metric("AI Integration", "Google Gemini")

    st.write(f"**Project:** {APP_NAME}")
    st.write(f"**Hackathon:** {HACKATHON_NAME}")
    st.write("**Problem Statement:** CivicConnect — Smart Civic Issue Reporting")

    st.caption(
        "Developed as a hackathon project. Features and deployment "
        "capabilities should be evaluated against the actual submitted build."
    )


def render(user):
    """Render the About Project page."""

    if not user:
        st.warning("Please log in to view project information.")
        return

    _render_hero()

    st.divider()

    _render_problem()

    st.divider()

    _render_solution()

    st.divider()

    _render_ai_section()

    st.divider()

    _render_technology_stack()

    st.divider()

    _render_responsible_ai()

    st.divider()

    _render_project_information()

    st.divider()

    st.markdown(
        "<div style='text-align:center; padding:15px;'>"
        "<h3>CivicConnect AI</h3>"
        "<p>Better reporting. Smarter decisions. Stronger communities.</p>"
        "</div>",
        unsafe_allow_html=True,
    )
