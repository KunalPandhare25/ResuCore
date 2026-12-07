import streamlit as st
from html import escape

from components.navigation import render_navigation, navigate_to

from components.workspace_ui import MODULES, render_module_page, render_profile

from modules.resume_analyzer import render_resume_analyzer

from services.resume_history_service import (
    fetch_statistics,
    fetch_history
)


# Dashboard header
def render_dashboard_header(user):

    first_name = escape(user["full_name"].strip().split()[0])

    initial = escape(user["full_name"].strip()[0].upper())

    st.html(f"""
        <div class="rc-dashboard-top">
            <div class="rc-breadcrumb">
                WORKSPACE / OVERVIEW
            </div>

            <div class="rc-user-avatar">
                {initial}
            </div>
        </div>

        <div class="rc-dash-hero">

            <div class="rc-dash-decoration"></div>

            <div class="rc-dash-eyebrow">
                ✦ YOUR CAREER. YOUR NEXT MOVE.
            </div>

            <div class="rc-dash-title">
                Welcome, {first_name}.
            </div>

            <div class="rc-dash-description">
                Build a stronger resume, discover
                your potential and move confidently
                toward your next opportunity.
            </div>

        </div>
    """)

    st.button(
        "Analyze your resume ↗",
        key="hero_analyze",
        type="primary",
        on_click=navigate_to,
        args=("resume_analyzer",),
    )


# Dynamic dashboard metrics
def render_metrics():

    user = st.session_state.get("user")

    response = fetch_statistics(
        user["user_id"]
    )

    if response["success"]:

        stats = response["statistics"]

        total_resumes = stats["total_resumes"]

        latest_skills = (
            stats["latest_skills"]
            if total_resumes else "—"
        )

        coverage = (
            f"{stats['latest_coverage']:g}%"
            if total_resumes else "—"
        )

    else:

        total_resumes = "—"
        latest_skills = "—"
        coverage = "—"

        st.warning(response["message"])

    metrics = [
        (
            "◫",
            "Saved resumes",
            total_resumes,
            "Your saved analyses"
        ),
        (
            "◎",
            "ATS Score",
            "—",
            "Coming in Phase 3"
        ),
        (
            "◈",
            "Skills identified",
            latest_skills,
            "Latest saved resume"
        ),
        (
            "◇",
            "Profile coverage",
            coverage,
            "Latest information coverage"
        )
    ]

    with st.container(key="dashboard_metrics"):

        columns = st.columns(4)

        for index, metric in enumerate(metrics):

            icon, label, value, description = metric

            with columns[index]:

                st.html(f"""
                    <div class="rc-metric-card">

                        <div class="rc-metric-icon">
                            {icon}
                        </div>

                        <div class="rc-metric-label">
                            {label}
                        </div>

                        <div class="rc-metric-value">
                            {value}
                        </div>

                        <div class="rc-metric-caption">
                            {description}
                        </div>

                    </div>
                """)
                
# Career toolkit
def render_toolkit():

    st.html("""
        <div class="rc-section-heading">
            <h2>Your career toolkit</h2>
            <p>
                Everything you need to prepare
                for your next opportunity.
            </p>
        </div>
    """)

    items = list(MODULES.items())

    with st.container(key="dashboard_toolkit"):

        for start in range(0, len(items), 3):

            columns = st.columns(3)

            for column, item in zip(columns, items[start : start + 3]):

                page, module = item

                with column:

                    with st.container(key=f"tool_{page}"):

                        st.html(f"""
                            <div class="rc-tool-card">

                                <div class="rc-tool-top">

                                    <div class="rc-tool-icon">
                                        {module['icon']}
                                    </div>

                                    <div class="rc-tool-number">
                                        {module['number']}
                                    </div>

                                </div>

                                <div class="rc-tool-title">
                                    {module['title']}
                                </div>

                                <div class="rc-tool-description">
                                    {module['description']}
                                </div>

                            </div>
                        """)

                        st.button(
                            "Explore module ↗",
                            key=f"open_{page}",
                            use_container_width=True,
                            on_click=navigate_to,
                            args=(page,),
                        )


# Dynamic recent resume activity
def render_activity():

    st.html("""
        <div class="rc-section-heading">

            <h2>Recent activity</h2>

            <p>
                Keep track of your career progress.
            </p>

        </div>
    """)

    user = st.session_state.get("user")

    response = fetch_history(
        user["user_id"]
    )

    if not response["success"]:

        st.warning(response["message"])
        return

    records = response["records"][:3]

    if not records:

        st.html("""
            <div class="rc-empty-state">

                <div class="rc-empty-icon">
                    ◷
                </div>

                <h3>
                    Your journey starts here.
                </h3>

                <p>
                    Analyze and save your first
                    resume to see your activity.
                </p>

            </div>
        """)

        st.button(
            "Get started ↗",
            key="activity_start",
            on_click=navigate_to,
            args=("resume_analyzer",)
        )

        return

    for record in records:

        filename = escape(
            record["file_name"]
        )

        updated_at = record["updated_at"]

        date = (
            updated_at.strftime("%d %b %Y")
            if hasattr(updated_at, "strftime")
            else str(updated_at)
        )

        st.html(f"""
            <div class="rc-recent-resume">

                <div class="rc-history-icon">
                    ◫
                </div>

                <div class="rc-recent-resume-info">

                    <div class="rc-recent-resume-name">
                        {filename}
                    </div>

                    <div class="rc-recent-resume-meta">
                        Resume analysis ·
                        {record["total_skills"]} skills ·
                        {escape(date)}
                    </div>

                </div>

            </div>
        """)

    st.button(
        "View all resume history ↗",
        key="dashboard_open_history",
        on_click=navigate_to,
        args=("profile",)
    )

# Main dashboard content
def render_overview(user):

    render_dashboard_header(user)

    render_metrics()

    render_toolkit()

    render_activity()

    st.html("""
        <div class="rc-dashboard-footer">
            ResuCore © 2026 · Analyze. Improve. Advance.
        </div>
    """)


# Protected application workspace
def render_dashboard():

    user = st.session_state.get("user")

    if not user:
        st.stop()

    current_page = render_navigation()

    with st.container(key="dashboard_workspace"):

        if current_page == "dashboard":

            render_overview(user)

        elif current_page == "profile":

            render_profile()

        elif current_page == "resume_analyzer":

            render_resume_analyzer()

        else:

            render_module_page(current_page)
