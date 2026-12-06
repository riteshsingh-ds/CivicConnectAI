"""
CivicConnect AI
Interactive Plotly Analytics Charts
"""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

CHART_TEMPLATE = "plotly_dark"

CHART_COLORS = [
    "#22D3EE",
    "#A855F7",
    "#38BDF8",
    "#34D399",
    "#FBBF24",
    "#FB7185",
    "#818CF8",
]


def _chart_layout(fig, title=None, height=350):
    """Apply a consistent dark neon dashboard design."""
    fig.update_layout(
        title=title,
        template=CHART_TEMPLATE,
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Inter, sans-serif",
            color="#E2E8F0",
            size=12,
        ),
        margin=dict(l=20, r=20, t=55, b=25),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
        ),
    )
    return fig


def render_status_chart(status_data):
    """Display complaint distribution by status."""
    if not status_data:
        st.info("No status data available yet.")
        return

    fig = px.pie(
        names=list(status_data.keys()),
        values=list(status_data.values()),
        hole=0.62,
        color_discrete_sequence=CHART_COLORS,
    )
    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        marker=dict(line=dict(color="#060D1B", width=2)),
    )
    _chart_layout(fig, "Issue Status Distribution", 340)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def render_category_chart(category_data):
    """Display the number of issues in each category."""
    if not category_data:
        st.info("No category data available yet.")
        return

    labels = list(category_data.keys())
    values = list(category_data.values())

    fig = px.bar(
        x=values,
        y=labels,
        orientation="h",
        color=values,
        color_continuous_scale=["#6366F1", "#22D3EE"],
        labels={"x": "Number of Issues", "y": "Category"},
    )
    fig.update_layout(coloraxis_showscale=False)
    fig.update_traces(
        marker_line_width=0,
        hovertemplate="%{y}: %{x} issues<extra></extra>",
    )
    _chart_layout(fig, "Issues by Category", 370)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def render_priority_chart(priority_data):
    """Display issue priority distribution."""
    if not priority_data:
        st.info("No priority data available yet.")
        return

    priority_color_map = {
        "Low": "#22D3EE",
        "Medium": "#FBBF24",
        "High": "#FB923C",
        "Critical": "#FB7185",
    }
    labels = list(priority_data.keys())
    values = list(priority_data.values())
    bar_colors = [priority_color_map.get(lbl, "#818CF8") for lbl in labels]

    fig = go.Figure(
        data=[
            go.Bar(
                x=labels,
                y=values,
                marker=dict(color=bar_colors),
                text=values,
                textposition="outside",
                hovertemplate="%{x}: %{y} issues<extra></extra>",
            )
        ]
    )
    fig.update_yaxes(title="Number of Issues", rangemode="tozero")
    _chart_layout(fig, "Issue Priority Overview", 340)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def render_daily_trend(trend_data):
    """Display daily issue reporting trends."""
    if not trend_data:
        st.info("No daily trend data available yet.")
        return

    dates = list(trend_data.keys())
    values = list(trend_data.values())

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=dates,
            y=values,
            mode="lines+markers",
            name="Reported Issues",
            line=dict(width=3, color="#22D3EE"),
            marker=dict(size=8, color="#A855F7"),
            fill="tozeroy",
            fillcolor="rgba(34,211,238,0.10)",
            hovertemplate="%{x}: %{y} issues<extra></extra>",
        )
    )
    fig.update_yaxes(title="Number of Issues", rangemode="tozero")
    fig.update_xaxes(title="Date")
    _chart_layout(fig, "Daily Reporting Trend (Last 14 Days)", 360)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def render_monthly_trend(monthly_data):
    """Display monthly complaint trends."""
    if not monthly_data:
        st.info("No monthly trend data available yet.")
        return

    months = list(monthly_data.keys())
    values = list(monthly_data.values())

    fig = go.Figure(
        data=[
            go.Bar(
                x=months,
                y=values,
                marker=dict(color="#A855F7"),
                text=values,
                textposition="outside",
                hovertemplate="%{x}: %{y} issues<extra></extra>",
            )
        ]
    )
    fig.update_yaxes(title="Issues", rangemode="tozero")
    fig.update_xaxes(title="Month")
    _chart_layout(fig, "Monthly Reporting Trend", 340)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def render_location_chart(location_data):
    """Display top locations by complaint volume."""
    if not location_data:
        st.info("No location data available yet.")
        return

    locations = list(location_data.keys())
    counts = list(location_data.values())

    fig = px.bar(
        x=counts,
        y=locations,
        orientation="h",
        color=counts,
        color_continuous_scale=["#A855F7", "#22D3EE"],
        labels={"x": "Complaints", "y": "Location"},
    )
    fig.update_layout(coloraxis_showscale=False)
    fig.update_traces(hovertemplate="%{y}: %{x} complaints<extra></extra>")
    _chart_layout(fig, "Top Locations by Complaint Volume", 340)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def render_analytics_dashboard(analytics):
    """Render the complete analytics chart grid."""
    if not analytics:
        st.info("Analytics will appear when issue reports are submitted.")
        return

    row1 = st.columns(2)
    with row1[0]:
        render_status_chart(analytics.get("status_distribution", {}))
    with row1[1]:
        render_priority_chart(analytics.get("priority_distribution", {}))

    row2 = st.columns(2)
    with row2[0]:
        render_category_chart(analytics.get("category_distribution", {}))
    with row2[1]:
        render_daily_trend(analytics.get("daily_trend", {}))

    row3 = st.columns(2)
    with row3[0]:
        render_monthly_trend(analytics.get("monthly_trend", {}))
    with row3[1]:
        render_location_chart(analytics.get("location_distribution", {}))
