"""
CivicConnect AI
Main Application Controller
"""

from datetime import datetime, timezone
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from config import APP_NAME, HACKATHON_NAME, PROJECT_TITLE, APP_VERSION
from database import init_db, ensure_admin
from auth import login_user, register_user, logout, is_session_expired
from ui.styles import load_css
from ui.components import (
    brand_header,
    event_marquee,
    page_footer,
)
from services.notification_service import (
    get_user_notifications,
    get_unread_count,
    mark_notification_read,
    mark_all_notifications_read,
)
from pages import (
    dashboard,
    report_issue,
    my_reports,
    operations,
    analytics,
    map_view,
    profile,
    about,
)

# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title=f"{APP_NAME} · {HACKATHON_NAME}",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

load_dotenv()
load_css()

# Initialize database, seed categories, and ensure admin if configured.
try:
    init_db()
    ensure_admin()
except Exception:
    st.error(
        "Database connection failed. Please verify DATABASE_URL in your .env or Streamlit Secrets."
    )
    st.stop()

# --------------------------------------------------
# NAVIGATION CONFIGURATION
# --------------------------------------------------

NAVIGATION = {
    "Overview": ("🏠", dashboard),
    "Report an Issue": ("📝", report_issue),
    "My Reports": ("📋", my_reports),
    "Civic Map": ("🗺️", map_view),
    "My Profile": ("👤", profile),
    "About Project": ("ℹ️", about),
}

ADMIN_PAGES = {
    "Operations Center": ("⚙️", operations),
    "Analytics": ("📊", analytics),
}


def initialize_session():
    """Initialize application session variables."""
    defaults = {
        "user": None,
        "login_time": None,
        "selected_page": "Overview",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# --------------------------------------------------
# AUTHENTICATION
# --------------------------------------------------

def render_login_sidebar():
    """Render a clean branded sidebar on the authentication screen."""
    logo_path = Path(__file__).resolve().parent / "assets" / "logo.png"
    if logo_path.is_file():
        st.sidebar.image(str(logo_path), width=64)

    st.sidebar.markdown(f"## 🌐 {APP_NAME}")
    st.sidebar.caption(f"{HACKATHON_NAME} · {PROJECT_TITLE}")
    st.sidebar.divider()
    st.sidebar.info("Sign in or create a citizen account to access the platform.")
    st.sidebar.caption(f"Version {APP_VERSION}")


def render_login_page():
    """Display login and registration forms."""
    render_login_sidebar()
    event_marquee()
    brand_header()

    st.markdown(
        "<div style='text-align:center; margin-bottom: 14px;'>"
        "<h2>Welcome to CivicConnect AI</h2>"
        "<p>Report civic issues. Track real-time progress. Empower smarter cities.</p>"
        "</div>",
        unsafe_allow_html=True,
    )

    login_tab, register_tab = st.tabs(["Sign In", "Create Account"])

    with login_tab:
        st.subheader("Sign in to your account")
        with st.form("login_form"):
            email = st.text_input("Email Address", placeholder="you@example.com")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Sign In", use_container_width=True)

            if submitted:
                if not email.strip() or not password:
                    st.error("Please enter your email and password.")
                else:
                    try:
                        user = login_user(email=email.strip(), password=password)
                        if user:
                            st.session_state["user"] = user
                            st.session_state["login_time"] = datetime.now(timezone.utc)
                            st.session_state["selected_page"] = "Overview"
                            st.success("Login successful!")
                            st.rerun()
                        else:
                            st.error("Invalid email or password.")
                    except Exception:
                        st.error("Unable to sign in. Please try again.")

    with register_tab:
        st.subheader("Create a citizen account")
        with st.form("register_form"):
            name = st.text_input("Full Name", placeholder="Enter your full name")
            email = st.text_input(
                "Email Address",
                placeholder="you@example.com",
                key="register_email",
            )
            password = st.text_input(
                "Create Password",
                type="password",
                key="register_password",
                help="At least 8 characters with uppercase, lowercase, and a number.",
            )
            confirm_password = st.text_input("Confirm Password", type="password")
            submitted = st.form_submit_button("Create Account", use_container_width=True)

            if submitted:
                try:
                    success, message = register_user(
                        name=name.strip(),
                        email=email.strip(),
                        password=password,
                        confirm_password=confirm_password,
                    )
                    if success:
                        st.success(message)
                        st.info("Your account has been created. Please sign in.")
                    else:
                        st.error(message)
                except Exception:
                    st.error("Unable to create your account. Please try again.")

    st.divider()
    st.caption(f"{APP_NAME} · {HACKATHON_NAME} · {PROJECT_TITLE}")


# --------------------------------------------------
# NOTIFICATION CENTER
# --------------------------------------------------

def render_notifications(user):
    """Display the logged-in user's notifications."""
    user_id = user["id"]
    try:
        unread_count = get_unread_count(user_id)
        with st.sidebar.expander(f"🔔 Notifications ({unread_count})", expanded=False):
            notifications = get_user_notifications(user_id, limit=20)
            if not notifications:
                st.caption("No notifications yet.")
            else:
                if unread_count > 0:
                    if st.button(
                        "Mark all as read",
                        key="mark_all_notifications",
                        use_container_width=True,
                    ):
                        mark_all_notifications_read(user_id)
                        st.rerun()

                for notification in notifications:
                    notification_id = notification["id"]
                    title = notification.get("title", "Notification")
                    message = notification.get("message", "")
                    is_read = notification.get("is_read", False)

                    if not is_read:
                        st.markdown(f"**🔵 {title}**")
                    else:
                        st.markdown(f"**{title}**")
                    st.caption(message)

                    if not is_read:
                        if st.button(
                            "Mark as read",
                            key=f"read_notification_{notification_id}",
                        ):
                            mark_notification_read(notification_id, user_id)
                            st.rerun()
                    st.divider()
    except Exception:
        st.sidebar.warning("Notifications are temporarily unavailable.")


# --------------------------------------------------
# SIDEBAR (GLOWING BOX NAVIGATION BUTTONS)
# --------------------------------------------------

def render_sidebar(user):
    """Render user information and glowing box navigation buttons."""
    logo_path = Path(__file__).resolve().parent / "assets" / "logo.png"
    if logo_path.is_file():
        st.sidebar.image(str(logo_path), width=64)

    st.sidebar.markdown(f"## 🌐 {APP_NAME}")
    st.sidebar.caption(f"{HACKATHON_NAME} · {PROJECT_TITLE}")
    st.sidebar.divider()

    st.sidebar.markdown("### Account")
    st.sidebar.write(f"**{user['name']}**")
    st.sidebar.caption(user["email"])
    role = user.get("role", "citizen")
    st.sidebar.markdown(f"Role: **{role.title()}**")
    st.sidebar.divider()

    available_pages = dict(NAVIGATION)
    if role == "admin":
        available_pages.update(ADMIN_PAGES)

    current_page = st.session_state.get("selected_page", "Overview")
    if current_page not in available_pages:
        current_page = "Overview"
        st.session_state["selected_page"] = current_page

    st.sidebar.markdown("### Navigation")
    for page_name, (icon, _module) in available_pages.items():
        is_active = page_name == current_page
        if st.sidebar.button(
            f"{icon}  {page_name}",
            key=f"nav_btn_{page_name}",
            type="primary" if is_active else "secondary",
            use_container_width=True,
        ):
            st.session_state["selected_page"] = page_name
            st.rerun()

    st.sidebar.divider()
    render_notifications(user)
    st.sidebar.divider()

    if st.sidebar.button("🚪  Sign Out", key="sign_out_btn", use_container_width=True):
        logout()

    st.sidebar.caption(f"Version {APP_VERSION}")
    return available_pages[st.session_state["selected_page"]][1]


# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------

def main():
    """Application entry point."""
    initialize_session()

    user = st.session_state.get("user")
    if user and is_session_expired(st.session_state.get("login_time")):
        st.warning("Your session has expired. Please sign in again.")
        logout()
        return

    if not user:
        render_login_page()
        return

    selected_module = render_sidebar(user)
    event_marquee()
    brand_header()
    selected_module.render(user)
    page_footer()


if __name__ == "__main__":
    main()
