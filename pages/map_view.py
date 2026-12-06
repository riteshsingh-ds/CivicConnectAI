
"""
CivicConnect AI
Civic Map

Displays reported civic issues using their submitted coordinates.
"""

import pandas as pd
import streamlit as st

from services.issue_service import (
    get_all_issues,
    get_user_issues,
)


def _get_map_records(issues):
    """Build a coordinate-only dataset for map visualization."""

    records = []

    for issue in issues:
        latitude = issue.get("latitude")
        longitude = issue.get("longitude")

        if latitude is None or longitude is None:
            continue

        try:
            latitude = float(latitude)
            longitude = float(longitude)
        except (TypeError, ValueError):
            continue

        if not (-90 <= latitude <= 90):
            continue

        if not (-180 <= longitude <= 180):
            continue

        records.append({
            "latitude": latitude,
            "longitude": longitude,
            "tracking_id": issue.get("tracking_id", "Unavailable"),
            "title": issue.get("title", "Untitled"),
            "category": issue.get("category", "Unknown"),
            "priority": issue.get("priority", "Unknown"),
            "status": issue.get("status", "Unknown"),
            "location": issue.get("location", "Not provided"),
        })

    return records


def _render_map(records):
    """Render the map and associated issue locations."""

    st.subheader("Reported Issue Locations")

    if not records:
        st.info(
            "No reports with valid coordinates are available. "
            "Citizens must provide latitude and longitude when "
            "submitting an issue for it to appear on this map."
        )
        return

    dataframe = pd.DataFrame(records)

    st.map(
        dataframe,
        latitude="latitude",
        longitude="longitude",
        size=30,
        color="#38BDF8",
        use_container_width=True,
    )

    st.caption(
        f"Displaying {len(records)} reports with valid coordinates."
    )


def _render_issue_directory(records):
    """Display a searchable list of mapped issues."""

    st.subheader("Mapped Issue Directory")

    if not records:
        return

    dataframe = pd.DataFrame(records)

    search = st.text_input(
        "Search mapped issues",
        placeholder="Search by tracking ID, title or location",
    )

    if search.strip():
        query = search.strip().lower()

        mask = dataframe.apply(
            lambda row: row.astype(str)
            .str.lower()
            .str.contains(query, regex=False)
            .any(),
            axis=1,
        )

        dataframe = dataframe[mask]

    st.dataframe(
        dataframe[
            [
                "tracking_id",
                "title",
                "category",
                "priority",
                "status",
                "location",
            ]
        ].rename(columns={
            "tracking_id": "Tracking ID",
            "title": "Issue",
            "category": "Category",
            "priority": "Priority",
            "status": "Status",
            "location": "Location",
        }),
        use_container_width=True,
        hide_index=True,
    )


def render(user):
    """Render the civic map for the authenticated user."""

    if not user:
        st.warning("Please log in to view the civic map.")
        return

    st.title("Civic Issue Map")

    st.caption(
        "Explore reported civic problems by their submitted geographic "
        "coordinates."
    )

    try:
        if user.get("role") == "admin":
            issues = get_all_issues(limit=1000)
        else:
            # Citizens can view only their own mapped reports.
            issues = get_user_issues(user["id"])

        issues = issues or []

    except Exception:
        st.error("Unable to load civic map data.")
        return

    records = _get_map_records(issues)

    st.divider()

    # Summary metrics
    total = len(issues)
    mapped = len(records)
    without_coordinates = total - mapped

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Reports", total)

    with col2:
        st.metric("Mapped Reports", mapped)

    with col3:
        st.metric("Without Coordinates", without_coordinates)

    st.divider()

    _render_map(records)

    st.divider()

    _render_issue_directory(records)

    st.divider()

    st.caption(
        "Map markers represent coordinates submitted by users. "
        "They are not independently verified locations."
    )
