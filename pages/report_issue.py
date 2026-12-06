"""
CivicConnect AI
Report Issue Page

Citizens can submit civic complaints.
Gemini AI analyzes the submitted issue.
"""

import json
import uuid
from io import BytesIO
from pathlib import Path

import streamlit as st
from PIL import Image

from config import (
    UPLOAD_DIR,
    MAX_UPLOAD_SIZE_MB,
)
from services.issue_service import create_issue, get_active_category_names
from services.notification_service import create_notification

ALLOWED_IMAGE_FORMATS = {
    "JPEG": ".jpg",
    "PNG": ".png",
    "WEBP": ".webp",
}


def _save_uploaded_image(uploaded_file):
    """Validate and safely save an uploaded image."""
    if uploaded_file is None:
        return None

    file_bytes = uploaded_file.getvalue()
    max_size = MAX_UPLOAD_SIZE_MB * 1024 * 1024

    if len(file_bytes) > max_size:
        raise ValueError(f"Image must be smaller than {MAX_UPLOAD_SIZE_MB} MB.")

    if not file_bytes:
        raise ValueError("The uploaded image is empty.")

    try:
        image = Image.open(BytesIO(file_bytes))
        image.verify()
        image = Image.open(BytesIO(file_bytes))

        image_format = image.format
        if image_format not in ALLOWED_IMAGE_FORMATS:
            raise ValueError("Only JPEG, PNG and WEBP images are supported.")

        extension = ALLOWED_IMAGE_FORMATS[image_format]
        filename = f"{uuid.uuid4().hex}{extension}"

        upload_directory = Path(UPLOAD_DIR)
        upload_directory.mkdir(parents=True, exist_ok=True)
        destination = upload_directory / filename

        image.save(destination, format=image_format)
        return str(destination)

    except ValueError:
        raise
    except Exception as error:
        raise ValueError(
            "Invalid image. Please upload a valid JPEG, PNG or WEBP file."
        ) from error


def _validate_coordinates(latitude, longitude):
    """Validate optional geographic coordinates."""
    if latitude is None and longitude is None:
        return None, None

    if latitude is None or longitude is None:
        raise ValueError("Enter both latitude and longitude, or leave both empty.")

    try:
        latitude = float(latitude)
        longitude = float(longitude)
    except (TypeError, ValueError):
        raise ValueError("Coordinates must be valid numbers.")

    if not -90 <= latitude <= 90:
        raise ValueError("Latitude must be between -90 and 90.")

    if not -180 <= longitude <= 180:
        raise ValueError("Longitude must be between -180 and 180.")

    return latitude, longitude


def _render_success(result):
    """Display successful complaint submission and Gemini AI analysis."""
    st.success("Your civic issue has been submitted successfully!")

    st.subheader("Your Tracking Information")
    tracking_id = result.get("tracking_id", "Unavailable")
    st.code(tracking_id, language=None)
    st.caption("Save this tracking ID to identify and track your complaint.")

    if result.get("ai_available"):
        st.success("Gemini AI analysis completed.")

        col1, col2 = st.columns(2)
        with col1:
            st.metric("AI Suggested Category", result.get("category", "Not available"))
        with col2:
            st.metric("AI Suggested Priority", result.get("priority", "Not available"))

        if result.get("ai_summary"):
            st.markdown("**AI Summary**")
            st.info(result["ai_summary"])

        if result.get("ai_suggested_department"):
            st.markdown("**Suggested Department**")
            st.write(result["ai_suggested_department"])

        # Parse full AI analysis for reasoning & safety indicators
        ai_details = {}
        if result.get("ai_analysis"):
            try:
                ai_details = json.loads(result["ai_analysis"])
            except Exception:
                ai_details = {}

        if ai_details.get("reasoning"):
            st.markdown("**AI Classification Reasoning**")
            st.write(ai_details["reasoning"])

        if ai_details.get("safety_flag"):
            st.warning(
                f"Urgency / Safety Indicator: {ai_details.get('safety_reason') or 'Potential public safety concern flagged for human review.'}"
            )

        confidence = result.get("ai_confidence")
        if confidence is not None:
            st.caption(
                f"AI confidence estimate: {float(confidence):.0%}. "
                "This is an AI-generated estimate, not a verified probability."
            )

        st.caption(
            "AI recommendations are suggestions only. Human administrators make final decisions."
        )
    else:
        st.warning(
            "Your complaint was saved, but Gemini AI analysis was unavailable. "
            "An administrator can review it manually."
        )

    st.markdown("---")
    st.write("**Current status:** Submitted")

    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("Report Another Issue", type="primary", use_container_width=True):
            st.session_state.pop("last_issue_result", None)
            st.rerun()
    with col_b:
        if st.button("View My Reports", use_container_width=True):
            st.session_state.pop("last_issue_result", None)
            st.session_state["selected_page"] = "My Reports"
            st.rerun()


def render(user):
    """Render the civic issue reporting form."""
    if not user:
        st.warning("Please log in before submitting a complaint.")
        return

    st.title("Report a Civic Issue")
    st.caption(
        "Help improve your community by reporting local infrastructure and public-service problems."
    )
    st.info(
        "Provide accurate details. Do not upload photographs containing unnecessary personal or sensitive information."
    )

    if st.session_state.get("last_issue_result"):
        _render_success(st.session_state["last_issue_result"])
        return

    categories = get_active_category_names()

    with st.form("civic_issue_form", clear_on_submit=False):
        st.subheader("Issue Details")

        title = st.text_input(
            "Issue Title",
            placeholder="Example: Large pothole near the main road",
            max_chars=150,
        )

        description = st.text_area(
            "Describe the Problem",
            placeholder=(
                "Explain what happened, how serious the issue is, "
                "and how it affects local residents..."
            ),
            height=140,
            max_chars=3000,
        )

        category = st.selectbox(
            "Issue Category",
            options=categories,
            index=0,
            help="Gemini AI may suggest a different category after analysis.",
        )

        st.subheader("Location Information")

        location = st.text_input(
            "Issue Location",
            placeholder="Example: MG Road, Indore, Madhya Pradesh",
            max_chars=250,
        )

        col1, col2 = st.columns(2)
        with col1:
            latitude_input = st.text_input("Latitude (Optional)", placeholder="22.7196")
        with col2:
            longitude_input = st.text_input("Longitude (Optional)", placeholder="75.8577")

        st.caption(
            "Coordinates are optional. Enter both values if you want the issue to appear on the civic map."
        )

        st.subheader("Photo Evidence")
        uploaded_file = st.file_uploader(
            "Upload an issue photograph (Optional)",
            type=["jpg", "jpeg", "png", "webp"],
            help=f"Maximum image size: {MAX_UPLOAD_SIZE_MB} MB.",
        )

        if uploaded_file:
            st.image(uploaded_file, caption="Uploaded evidence preview", use_container_width=True)

        st.markdown("---")
        consent = st.checkbox(
            "I confirm that the information provided is accurate to the best of my knowledge."
        )

        submitted = st.form_submit_button(
            "Submit Civic Report",
            type="primary",
            use_container_width=True,
        )

    if not submitted:
        return

    if not title.strip():
        st.error("Please enter an issue title.")
        return
    if not description.strip():
        st.error("Please describe the issue.")
        return
    if not location.strip():
        st.error("Please enter the issue location.")
        return
    if not consent:
        st.error("Please confirm the accuracy of your report.")
        return

    try:
        latitude, longitude = _validate_coordinates(
            latitude_input.strip() or None,
            longitude_input.strip() or None,
        )
        saved_image_path = _save_uploaded_image(uploaded_file)

        with st.spinner("Submitting your report and analyzing it with Gemini AI..."):
            result = create_issue(
                user_id=user["id"],
                title=title.strip(),
                description=description.strip(),
                category=category,
                location=location.strip(),
                image_path=saved_image_path,
                latitude=latitude,
                longitude=longitude,
            )

        if not result:
            raise RuntimeError("The issue service returned no result.")

        try:
            create_notification(
                user_id=user["id"],
                title="Civic Report Submitted",
                message=f"Your report {result.get('tracking_id', '')} has been submitted successfully.",
                issue_id=result.get("id"),
                notification_type="success",
            )
        except Exception:
            pass

        st.session_state["last_issue_result"] = result
        st.rerun()

    except ValueError as error:
        st.error(str(error))
    except Exception as error:
        st.error("We could not submit your report. Please try again.")
        st.caption(f"Technical details: {error}")
