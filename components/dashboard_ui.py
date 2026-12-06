import streamlit as st
from html import escape

from components.navigation import render_navigation, navigate_to

from components.workspace_ui import MODULES, render_module_page, render_profile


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


# Dashboard metrics
def render_metrics():

    metrics = [
        ("◫", "ATS Score", "—", "No analysis yet"),
        ("◎", "Job Match", "—", "No job selected"),
        ("◈", "Skills Identified", "—", "Awaiting analysis"),
        ("☷", "Interviews", "—", "Not started"),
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


# Recent activity
def render_activity():

    st.html("""
        <div class="rc-section-heading">
            <h2>Recent activity</h2>
            <p>
                Keep track of your career progress.
            </p>
        </div>

        <div class="rc-empty-state">

            <div class="rc-empty-icon">◷</div>

            <h3>Your journey starts here.</h3>

            <p>
                Resume analysis, job matches and
                interview sessions will appear here
                when those modules are available.
            </p>

        </div>
    """)

    st.button(
        "Get started ↗",
        key="activity_start",
        on_click=navigate_to,
        args=("resume_analyzer",),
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

        else:
            render_module_page(current_page)
