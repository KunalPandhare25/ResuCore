import streamlit as st
from html import escape

from components.navigation import render_navigation, navigate_to
from components.workspace_ui import MODULES, render_module_page, render_profile

from modules.resume_analyzer import render_resume_analyzer
from modules.job_matcher import render_job_matcher

from services.resume_history_service import (
    fetch_statistics,
    fetch_history,
    fetch_latest_ats_score
)

from services.match_history_service import (
    fetch_match_statistics
)

from modules.resume_rewriter import (
    render_resume_rewriter
)

from services.ai_usage_service import (
    fetch_ai_usage
)

from services.career_history_service import (
    fetch_career_statistics
)

from modules.career_gap import (
    render_career_gap
)

from modules.career_paths import (
    render_career_paths
)

from modules.reality_check import (
    render_reality_check
)

from modules.job_readiness import (
    render_job_readiness
)

from modules.mock_interview import (
    render_mock_interview
)

from components.analytics_ui import (
    render_analytics_dashboard
)

from components.trends_ui import (
    render_career_trends
)

from components.career_action_ui import (
    render_career_action_center
)

from components.career_export_ui import (
    render_career_exports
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


# Render career intelligence metrics
def render_career_intelligence_metrics(user):

    user_id = user["user_id"]

    resume_response = fetch_statistics(
        user_id
    )

    ats_response = fetch_latest_ats_score(
        user_id
    )

    match_response = fetch_match_statistics(
        user_id
    )

    resume_count = "N/A"

    if resume_response["success"]:

        statistics = resume_response.get(
            "statistics", {}
        )

        resume_count = statistics.get(
            "total_resumes",
            statistics.get(
                "total_analyses",
                "N/A"
            )
        )

    ats_score = "N/A"

    if ats_response["success"]:

        record = ats_response["record"]

        if record and record["ats_score"] is not None:

            ats_score = (
                f'{float(record["ats_score"]):g}/100'
            )

    match_count = "N/A"

    best_score = "N/A"

    latest = None

    if match_response["success"]:

        statistics = match_response[
            "statistics"
        ]

        match_count = statistics[
            "total_matches"
        ]

        best = statistics[
            "best_full_score"
        ]

        if best is not None:

            best_score = f"{float(best):g}%"

        latest = statistics.get(
            "latest_match"
        )

    with st.container(
        key="career_intelligence_metrics"
    ):

        first, second, third, fourth = (
            st.columns(4)
        )

        with first:

            st.metric(
                "Saved resumes",
                resume_count
            )

        with second:

            st.metric(
                "Latest ATS score",
                ats_score
            )

        with third:

            st.metric(
                "Job comparisons",
                match_count
            )

        with fourth:

            st.metric(
                "Best full match",
                best_score
            )

    if latest:

        st.subheader(
            "Recent job comparison"
        )

        score = latest[
            "compatibility_score"
        ]

        display_score = (
            "N/A"
            if score is None
            else f"{float(score):g}%"
        )

        with st.container(
            key="latest_job_comparison",
            border=True
        ):

            left, right = st.columns([3, 1])

            with left:

                st.text(
                    latest["job_title"]
                )

                st.text(
                    latest["company"]
                )

            with right:

                st.metric(
                    "Compatibility",
                    display_score
                )

            st.caption(
                latest["evaluation_type"].title()
                + " evaluation"
            )

            st.button(
                "View comparison history",
                key="dashboard_match_history",
                on_click=navigate_to,
                args=("profile",)
            )

# Render compact AI usage overview
def render_dashboard_ai_usage(user):

    response = fetch_ai_usage(
        user["user_id"]
    )

    if not response["success"]:
        return

    stats = response["statistics"]

    st.subheader("AI intelligence")

    with st.container(
        key="dashboard_ai_usage",
        border=True
    ):

        left, right = st.columns(2)

        with left:

            st.metric(
                "Remaining AI requests",
                stats["remaining_requests"]
            )

        with right:

            st.metric(
                "Saved AI results",
                stats["saved_generations"]
            )

        limit = stats["daily_limit"]

        progress = (
            min(
                1.0,
                stats["daily_requests"] / limit
            )
            if limit else 1.0
        )

        st.progress(progress)

        st.caption(
            f'{stats["daily_requests"]} of '
            f'{limit} daily requests used.'
        )

        st.button(
            "View AI history",
            key="dashboard_open_ai_history",
            on_click=navigate_to,
            args=("profile",)
        )
        
# Open career history from dashboard
def open_career_history():

    st.session_state[
        "profile_workspace_section"
    ] = "Career history"

    navigate_to("profile")


# Render career development overview
def render_dashboard_career_progress(user):

    response = fetch_career_statistics(
        user["user_id"]
    )

    if not response["success"]:

        return

    statistics = response["statistics"]

    st.subheader("Your career development")

    metrics = [

        (
            "SAVED CAREER REPORTS",
            statistics["total_reports"]
        ),

        (
            "LEARNING ROADMAPS",
            statistics["total_roadmaps"]
        ),

        (
            "CAREER ASSESSMENTS",
            statistics["total_assessments"]
        ),

        (
            "COMPLETED MILESTONES",
            statistics["completed_milestones"]
        )
    ]

    cards = "".join(

        f"""
        <div class="rc-ch-metric">

            <div class="rc-ch-label">
                {escape(label)}
            </div>

            <strong>{escape(str(value))}</strong>

        </div>
        """

        for label, value in metrics
    )

    st.html(
        '<div class="rc-ch-metrics-four">'
        + cards
        + "</div>"
    )

    st.button(

        "Explore career development history ↗",

        key="dashboard_open_career_history",

        on_click=open_career_history,

        use_container_width=True
    )
        
# Main dashboard content
def render_overview(user):

    render_dashboard_header(user)
    
    render_analytics_dashboard(
        user["user_id"]
    )
    
    render_career_action_center(
        user["user_id"]
    )   
    render_career_trends(
        user["user_id"]
    )
    
    render_career_exports(
        user["user_id"]
    )
        


    render_career_intelligence_metrics(user)
    
    render_dashboard_ai_usage(user)
    
    render_dashboard_career_progress(user)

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

    with st.container(
        key="dashboard_workspace"
    ):

        if current_page == "dashboard":

            render_overview(user)

        elif current_page == "profile":

            render_profile()

        elif current_page == "resume_analyzer":

            render_resume_analyzer()

        elif current_page == "job_matcher":

            render_job_matcher()

        elif current_page == "resume_rewriter":

            render_resume_rewriter()
        
        elif current_page == "career_gap":
            
            render_career_gap()
            
        elif current_page == "career_predictor":

            render_career_paths() 
            
        elif current_page == "reality_check":
            
            render_reality_check()

        elif current_page == "job_readiness":

            render_job_readiness()
            
        elif current_page == "mock_interview":
            
            render_mock_interview()
        
        else:

            render_module_page(
                current_page
            )
