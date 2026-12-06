"""
CivicConnect AI
User Profile Page

Allows citizens and administrators to view account details,
update their display name, and change their password securely.
"""

import streamlit as st

from auth import update_user_profile, change_user_password
from services.issue_service import get_user_issues


def render(user):
    """Render the user profile and security settings page."""
    if not user:
        st.warning("Please log in to view your profile.")
        return

    st.title("My Profile")
    st.caption("Manage your CivicConnect AI account details and password security.")

    st.divider()

    # Account Summary
    created_at = user.get("created_at")
    member_since = (
        created_at.strftime("%d %b %Y")
        if hasattr(created_at, "strftime")
        else "Active Account"
    )

    try:
        my_issues = get_user_issues(user["id"]) or []
    except Exception:
        my_issues = []

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Account Role", str(user.get("role", "citizen")).title())
    with col2:
        st.metric("Member Since", member_since)
    with col3:
        st.metric("Reports Submitted", len(my_issues))

    st.divider()

    left_col, right_col = st.columns(2)

    with left_col:
        st.subheader("Profile Details")
        with st.form("update_profile_form"):
            st.text_input("Email Address", value=user.get("email", ""), disabled=True)
            new_name = st.text_input(
                "Full Name",
                value=user.get("name", ""),
                max_chars=100,
            )
            save_profile = st.form_submit_button(
                "Update Profile",
                type="primary",
                use_container_width=True,
            )

        if save_profile:
            success, message = update_user_profile(user["id"], new_name)
            if success:
                st.session_state["user"]["name"] = new_name.strip()
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    with right_col:
        st.subheader("Change Password")
        with st.form("change_password_form", clear_on_submit=True):
            current_password = st.text_input("Current Password", type="password")
            new_password = st.text_input("New Password", type="password")
            confirm_password = st.text_input("Confirm New Password", type="password")
            save_password = st.form_submit_button(
                "Update Password",
                type="primary",
                use_container_width=True,
            )

        if save_password:
            success, message = change_user_password(
                user_id=user["id"],
                current_password=current_password,
                new_password=new_password,
                confirm_password=confirm_password,
            )
            if success:
                st.success(message)
            else:
                st.error(message)
