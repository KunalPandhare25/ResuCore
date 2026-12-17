from html import escape

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from services.trends_service import (
    TREND_PERIODS,
    fetch_career_trends
)

from services.interview_progress_service import (
    build_interview_progress
)


# Career analytics color palette
CHART_COLORS = [
    "#65B891",
    "#64B5CD",
    "#E4B86A",
    "#AD96E8",
    "#719EEB"
]


CHART_CONFIG = {
    "displaylogo": False,
    "responsive": True,
    "displayModeBar": False
}


# Escape dynamic HTML
def safe(value):

    return escape(str(value))


# Retrieve theme-aware chart colors
def get_chart_theme():

    dark_mode = (
        st.session_state.get("rc_theme_mode", "light")
        == "dark"
    )

    if dark_mode:

        return {
            "text": "#E6EFEA",
            "muted": "#A5B9B0",
            "grid": "rgba(190,220,200,0.10)",
            "border": "#34473F",
            "tooltip": "#24382F",
            "accent": "#D5FFA0"
        }

    return {
        "text": "#19352B",
        "muted": "#657970",
        "grid": "rgba(25,53,43,0.08)",
        "border": "#DCE5DF",
        "tooltip": "#FFFFFF",
        "accent": "#387A58"
    }


# Maintain consistent module colors across charts
def get_module_colors(report):

    return {
        item["activity_type"]: CHART_COLORS[
            index % len(CHART_COLORS)
        ]

        for index, item in enumerate(
            report["distribution"]
        )
    }


# Apply shared theme-aware chart formatting
def configure_chart(
    figure,
    height=320,
    show_legend=False
):

    colors = get_chart_theme()

    figure.update_layout(

        template="none",

        height=height,

        autosize=True,

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="rgba(0,0,0,0)",

        font=dict(
            family="Inter, Arial, sans-serif",
            size=12,
            color=colors["text"]
        ),

        margin=dict(
            l=20,
            r=28,
            t=15,
            b=75 if show_legend else 35
        ),

        bargap=0.35,

        showlegend=show_legend,

        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.18,
            xanchor="left",
            x=0,

            font=dict(
                size=11,
                color=colors["text"]
            ),

            bgcolor="rgba(0,0,0,0)"
        ),

        hoverlabel=dict(
            bgcolor=colors["tooltip"],

            bordercolor=colors["border"],

            font=dict(
                size=12,
                color=colors["text"]
            ),

            namelength=-1
        ),

        transition=dict(
            duration=300,
            easing="cubic-in-out"
        )
    )

    figure.update_xaxes(

        showgrid=False,

        showline=True,

        linecolor=colors["border"],

        zeroline=False,

        automargin=True,

        tickfont=dict(
            color=colors["muted"],
            size=11
        ),

        title_font=dict(
            color=colors["text"],
            size=12
        ),

        fixedrange=True
    )

    figure.update_yaxes(

        showgrid=True,

        gridcolor=colors["grid"],

        showline=False,

        zeroline=False,

        automargin=True,

        tickfont=dict(
            color=colors["muted"],
            size=11
        ),

        title_font=dict(
            color=colors["text"],
            size=12
        ),

        fixedrange=True
    )

    return figure


# Render trend summary cards
def render_trend_metrics(report):

    metrics = [

        (
            "Saved activity",
            report["total_activity"]
        ),

        (
            "Active days",
            report["active_days"]
        ),

        (
            "Modules used",

            sum(
                item["total"] > 0

                for item in report["distribution"]
            )
        )
    ]

    cards = ""

    for label, value in metrics:

        cards += f"""
            <div class="rc-trend-metric">

                <span>{safe(label)}</span>

                <strong>{safe(value)}</strong>

            </div>
        """

    st.html(f"""
        <div class="rc-trend-metric-grid">
            {cards}
        </div>
    """)


# Render daily activity timeline
def render_activity_timeline(report):

    st.subheader("Career activity timeline")

    st.caption(
        "Track your saved career activities over time."
    )

    if report["total_activity"] == 0:

        st.info(
            "No saved activity was recorded "
            "during this period."
        )

        return

    frame = pd.DataFrame(
        report["activity_series"]
    )

    frame["date"] = pd.to_datetime(
        frame["date"]
    )

    figure = px.bar(

        frame,

        x="date",

        y="total",

        color="activity_type",

        labels={
            "date": "Date",
            "total": "Saved items",
            "activity_type": "Module"
        },

        color_discrete_map=get_module_colors(
            report
        ),

        barmode="stack"
    )

    configure_chart(
        figure,
        height=350,
        show_legend=True
    )

    figure.update_layout(

        legend_title_text="",

        hovermode="closest",

        bargap=0.28
    )

    figure.update_traces(

        marker_line_width=0,

        hovertemplate=(
            "%{x|%d %b %Y}<br>"
            "Saved items: %{y}"
            "<extra>%{fullData.name}</extra>"
        )
    )

    figure.update_yaxes(

        rangemode="tozero",

        tickformat=",d",

        dtick=1,

        title=None
    )

    figure.update_xaxes(

        type="date",

        tickformat="%d %b",

        nticks=7,

        title=None
    )

    st.plotly_chart(

        figure,

        width="stretch",

        theme=None,

        key="career_activity_timeline",

        config=CHART_CONFIG
    )


# Render module activity distribution
def render_activity_distribution(report):

    st.subheader("Activity by module")

    st.caption(
        "Understand how your career preparation "
        "is distributed across modules."
    )

    if report["total_activity"] == 0:

        st.info(
            "Complete and save career activities "
            "to view this breakdown."
        )

        return

    frame = pd.DataFrame(
        report["distribution"]
    )

    frame = frame.sort_values(

        by="total",

        ascending=False
    )

    colors = get_chart_theme()

    figure = px.bar(

        frame,

        x="total",

        y="activity_type",

        color="activity_type",

        orientation="h",

        text="total",

        color_discrete_map=get_module_colors(
            report
        ),

        labels={
            "total": "Saved items",
            "activity_type": "Module"
        }
    )

    configure_chart(
        figure,
        height=290
    )

    figure.update_layout(

        showlegend=False,

        bargap=0.48
    )

    figure.update_yaxes(

        autorange="reversed",

        showgrid=False,

        title=None
    )

    maximum = int(
        frame["total"].max()
    )

    figure.update_xaxes(

        rangemode="tozero",

        range=[
            0,
            maximum + max(1, maximum * 0.15)
        ],

        showgrid=True,

        gridcolor=colors["grid"],

        tickformat=",d",

        dtick=1,

        title=None
    )

    figure.update_traces(

        textposition="outside",

        textfont=dict(
            size=12,
            color=colors["text"]
        ),

        cliponaxis=False,

        marker_line_width=0,

        hovertemplate=(
            "%{y}<br>"
            "Saved items: %{x}"
            "<extra></extra>"
        )
    )

    st.plotly_chart(

        figure,

        width="stretch",

        theme=None,

        key="career_activity_distribution",

        config=CHART_CONFIG
    )


# Render comparable interview performance
def render_interview_trends(report):

    st.subheader("Interview performance trend")

    st.caption(
        "Compare your performance across "
        "similar interview attempts."
    )

    groups = report["interview_groups"]

    if not groups:

        st.info(
            "Complete and fully evaluate an interview "
            "to begin tracking performance."
        )

        return

    selected = st.selectbox(

        "Compare interview attempts",

        options=list(
            range(len(groups))
        ),

        format_func=lambda index: (
            groups[index]["label"]
        ),

        key="analytics_interview_group"
    )

    records = groups[selected]["records"]

    if not records:

        st.info(
            "No comparable interview attempts found."
        )

        return

    progress = build_interview_progress(

        records,

        records[0]
    )

    attempts = progress["attempts"]

    if not attempts:

        st.info(
            "No evaluated interview attempts available."
        )

        return

    columns = st.columns(3)

    columns[0].metric(

        "Latest score",

        f'{progress["latest_score"]:g}%'
    )

    columns[1].metric(

        "Best score",

        f'{progress["best_score"]:g}%'
    )

    change = progress["overall_change"]

    columns[2].metric(

        "Change from first",

        f"{change:+g} pp"
        if change is not None
        else "—"
    )

    colors = get_chart_theme()

    figure = go.Figure(

        go.Scatter(

            x=[
                item["attempt_number"]
                for item in attempts
            ],

            y=[
                item["score"]
                for item in attempts
            ],

            customdata=[
                item["date"].strftime(
                    "%d %b %Y"
                )
                for item in attempts
            ],

            mode="lines+markers",

            line=dict(

                color=colors["accent"],

                width=3
            ),

            marker=dict(

                size=10,

                color=colors["accent"],

                line=dict(
                    color=colors["border"],
                    width=2
                )
            ),

            fill="tozeroy",

            fillcolor="rgba(101,184,145,0.10)",

            hovertemplate=(
                "Attempt %{x}<br>"
                "Date: %{customdata}<br>"
                "Score: %{y:.1f}%"
                "<extra></extra>"
            )
        )
    )

    configure_chart(

        figure,

        height=320
    )

    figure.update_yaxes(

        range=[0, 100],

        ticksuffix="%",

        dtick=20,

        title="Evaluated score"
    )

    figure.update_xaxes(

        title="Interview attempt",

        dtick=1
    )

    st.plotly_chart(

        figure,

        width="stretch",

        theme=None,

        key="career_interview_trends",

        config=CHART_CONFIG
    )

    if len(attempts) < 2:

        st.caption(
            "Complete another comparable interview "
            "to measure changes over time."
        )

    st.caption(
        "Only fully evaluated interviews with matching "
        "roles, difficulty, type and question count "
        "are compared."
    )


# Main career trends dashboard
def render_career_trends(user_id):

    user = st.session_state.get("user")

    if not user or user["user_id"] != user_id:

        st.error(
            "Authentication required."
        )

        return

    with st.container(key="career_trends"):

        st.html("""
            <div class="rc-trend-heading">

                <h2>Career progress</h2>

                <p>
                    Track your preparation and
                    understand changes over time.
                </p>

            </div>
        """)

        days = st.selectbox(

            "Analytics period",

            options=TREND_PERIODS,

            index=1,

            format_func=lambda value: (
                f"Last {value} days"
            ),

            key="career_analytics_period"
        )

        response = fetch_career_trends(

            user_id,

            days
        )

        if not response["success"]:

            st.warning(
                response["message"]
            )

            return

        report = response["report"]

        st.caption(
            f'{report["start_date"]} to '
            f'{report["end_date"]} · UTC'
        )

        render_trend_metrics(report)

        with st.container(
            key="career_timeline_panel"
        ):

            render_activity_timeline(report)

        with st.container(
            key="career_distribution_panel"
        ):

            render_activity_distribution(report)

        with st.container(
            key="career_interview_panel"
        ):

            render_interview_trends(report)