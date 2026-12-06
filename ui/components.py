"""
CivicConnect AI
Reusable UI Components
"""

import html
import streamlit as st

from config import (
    APP_NAME,
    HACKATHON_NAME,
    HACKATHON_EDITION,
    PROJECT_TITLE,
    PROBLEM_STATEMENT,
)


def event_marquee():
    """Display a continuously moving hackathon banner."""
    message = (
        f"{HACKATHON_NAME} ({HACKATHON_EDITION})  ✦  "
        f"{APP_NAME.upper()}  ✦  "
        f"{PROJECT_TITLE.upper()}  ✦  "
        "POWERED BY GOOGLE GEMINI AI  ✦  "
    )
    safe_message = html.escape(message)

    st.markdown(
        f"""
        <div class="hackathon-marquee">
            <div class="marquee-track">
                <span class="marquee-text">{safe_message}</span>
                <span class="marquee-text">{safe_message}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def brand_header():
    """
    Display the animated glowing CivicConnect AI brand header
    with MLH HACKDAYS 3.0 and the platform title.
    """
    safe_name = html.escape(APP_NAME)
    safe_hackathon = html.escape(f"{HACKATHON_NAME} · {HACKATHON_EDITION}")
    safe_title = html.escape(PROJECT_TITLE)
    safe_ps = html.escape(PROBLEM_STATEMENT)

    st.markdown(
        f"""
        <div class="brand-header">
            <div class="brand-header-top">
                <div class="brand-title">
                    🌐 {safe_name}
                </div>
                <div class="hackathon-pill">
                    ⚡ {safe_hackathon}
                </div>
            </div>
            <div class="brand-subtitle">
                {safe_title}
            </div>
            <div class="brand-problem-tag">
                {safe_ps}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_heading(title: str, subtitle: str = ""):
    """Display a consistent section heading."""
    safe_title = html.escape(str(title))
    safe_subtitle = html.escape(str(subtitle))

    st.markdown(
        f"""
        <div style="margin: 20px 0 14px 0;">
            <h2 style="font-size: 24px; margin-bottom: 4px; color: #f1f5f9;">
                {safe_title}
            </h2>
            <p style="color: #94a3b8; font-size: 13px; margin-top: 0;">
                {safe_subtitle}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def glass_card(title: str, content: str, icon: str = "✨"):
    """Display a reusable glassmorphism information card."""
    safe_title = html.escape(str(title))
    safe_content = html.escape(str(content))
    safe_icon = html.escape(str(icon))

    st.markdown(
        f"""
        <div class="glass-card">
            <div style="font-size: 24px; margin-bottom: 10px;">
                {safe_icon}
            </div>
            <h3 style="font-size: 17px; margin: 0 0 8px 0; color: #f1f5f9;">
                {safe_title}
            </h3>
            <p style="font-size: 13px; line-height: 1.65; color: #94a3b8; margin: 0;">
                {safe_content}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def status_badge(status: str):
    """Display a colored issue status badge."""
    colors = {
        "Submitted": ("#1d4ed8", "#bfdbfe"),
        "In Progress": ("#92400e", "#fde68a"),
        "Resolved": ("#166534", "#bbf7d0"),
        "Rejected": ("#991b1b", "#fecaca"),
    }
    background, foreground = colors.get(status, ("#334155", "#e2e8f0"))
    safe_status = html.escape(str(status))

    st.markdown(
        f"""
        <span style="
            display: inline-block;
            padding: 5px 12px;
            border-radius: 999px;
            background: {background};
            color: {foreground};
            font-size: 11px;
            font-weight: 700;
        ">
            {safe_status}
        </span>
        """,
        unsafe_allow_html=True,
    )


def priority_badge(priority: str):
    """Display a colored priority badge."""
    colors = {
        "Low": ("#164e63", "#a5f3fc"),
        "Medium": ("#854d0e", "#fef08a"),
        "High": ("#9a3412", "#fed7aa"),
        "Critical": ("#991b1b", "#fecaca"),
    }
    background, foreground = colors.get(priority, ("#334155", "#e2e8f0"))
    safe_priority = html.escape(str(priority))

    st.markdown(
        f"""
        <span style="
            display: inline-block;
            padding: 5px 12px;
            border-radius: 999px;
            background: {background};
            color: {foreground};
            font-size: 11px;
            font-weight: 700;
        ">
            {safe_priority}
        </span>
        """,
        unsafe_allow_html=True,
    )


def metric_card(label: str, value, icon: str = "📊"):
    """Display a custom glassmorphic dashboard metric card."""
    safe_label = html.escape(str(label))
    safe_value = html.escape(str(value))
    safe_icon = html.escape(str(icon))

    st.markdown(
        f"""
        <div class="glass-card">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <span style="font-size: 13px; color: #94a3b8; font-weight: 600;">
                    {safe_label}
                </span>
                <span style="font-size: 22px;">{safe_icon}</span>
            </div>
            <div style="font-size: 28px; font-weight: 800; color: #22d3ee; margin-top: 10px;">
                {safe_value}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def page_footer():
    """Display the common project footer."""
    safe_name = html.escape(APP_NAME)
    safe_hackathon = html.escape(HACKATHON_NAME)
    safe_title = html.escape(PROJECT_TITLE)

    st.markdown(
        f"""
        <div style="
            text-align: center;
            padding: 24px 10px;
            margin-top: 40px;
            border-top: 1px solid rgba(148, 163, 184, 0.16);
            color: #64748b;
            font-size: 12px;
        ">
            <strong style="color: #22d3ee;">{safe_name}</strong> · {safe_hackathon}
            <br>
            {safe_title}
        </div>
        """,
        unsafe_allow_html=True,
    )
