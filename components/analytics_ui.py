from html import escape

import streamlit as st

from components.navigation import navigate_to

from services.analytics_service import (
    fetch_analytics
)


# Escape dynamic HTML
def safe(value):

    return escape(str(value))


# Format percentages
def format_percentage(value):

    if value is None:
        return "—"

    return f"{value:g}%"


# Render reusable progress bar
def render_progress_bar(value):

    if value is None:
        return ""

    width = max(
        0,
        min(100, float(value))
    )

    return f"""
        <div class="rc-ua-track">

            <div
                class="rc-ua-fill"
                style="width:{width}%"
            ></div>

        </div>
    """


# Render unified activity metrics
def render_activity_metrics(analytics):

    counts = analytics["counts"]

    metrics = [

        (
            "Saved resumes",
            counts["resume_count"],
            "Resume analyses"
        ),

        (
            "Job matches",
            counts["job_match_count"],
            "Saved comparisons"
        ),

        (
            "AI results",
            counts["ai_result_count"],
            "Saved AI assistance"
        ),

        (
            "Career reports",
            counts["career_report_count"],
            "Career intelligence"
        ),

        (
            "Mock interviews",
            counts["interview_count"],
            "Saved practice attempts"
        )
    ]

    cards = ""

    for label, value, description in metrics:

        cards += f"""
            <div class="rc-ua-metric">

                <div class="rc-ua-metric-label">
                    {safe(label)}
                </div>

                <div class="rc-ua-metric-value">
                    {value}
                </div>

                <div class="rc-ua-metric-caption">
                    {safe(description)}
                </div>

            </div>
        """

    st.html(f"""
        <div class="rc-ua-overview-heading">

            <h2>Career activity</h2>

            <span>
                {analytics["total_saved_activity"]}
                saved items
            </span>

        </div>

        <div class="rc-ua-metric-grid">
            {cards}
        </div>
    """)


# Create resume summary panel
def create_resume_summary(analytics):

    resume = analytics["latest_resume"]

    if resume is None:

        return """
            <section class="rc-ua-panel">

                <h3>Resume overview</h3>

                <div class="rc-ua-empty">

                    <p>No saved resume analysis yet.</p>

                    <small>
                        Analyze your resume to view
                        your professional profile.
                    </small>

                </div>

            </section>
        """

    coverage = resume["profile_coverage"]

    return f"""
        <section class="rc-ua-panel">

            <h3>Resume overview</h3>

            <div class="rc-ua-file">

                <div class="rc-ua-file-icon">
                    ◫
                </div>

                <div>

                    <strong>
                        {safe(resume["file_name"])}
                    </strong>

                    <small>Latest saved resume</small>

                </div>

            </div>

            <div class="rc-ua-stat-row">

                <span>Skills identified</span>

                <strong>
                    {resume["total_skills"]}
                </strong>

            </div>

            <div class="rc-ua-stat-row">

                <span>Profile coverage</span>

                <strong>
                    {format_percentage(coverage)}
                </strong>

            </div>

            {render_progress_bar(coverage)}

            <p class="rc-ua-note">
                Coverage reflects available profile information,
                not ATS compatibility.
            </p>

        </section>
    """


# Create interview activity panel
def create_interview_summary(analytics):

    counts = analytics["counts"]

    if counts["interview_count"] == 0:

        return """
            <section class="rc-ua-panel">

                <h3>Interview activity</h3>

                <div class="rc-ua-empty">

                    <p>No saved interviews yet.</p>

                    <small>
                        Complete a mock interview to
                        establish your practice history.
                    </small>

                </div>

            </section>
        """

    coverage = analytics[
        "fully_evaluated_percentage"
    ]

    return f"""
        <section class="rc-ua-panel">

            <h3>Interview activity</h3>

            <div class="rc-ua-stat-row">

                <span>Completed interviews</span>

                <strong>
                    {counts["completed_interviews"]}
                </strong>

            </div>

            <div class="rc-ua-stat-row">

                <span>Evaluated answers</span>

                <strong>
                    {counts["evaluated_answers"]}
                </strong>

            </div>

            <div class="rc-ua-stat-row">

                <span>Fully evaluated attempts</span>

                <strong>
                    {counts["fully_evaluated_interviews"]}
                    / {counts["interview_count"]}
                </strong>

            </div>

            {render_progress_bar(coverage)}

            <p class="rc-ua-note">
                {format_percentage(coverage)}
                of saved interviews are fully evaluated.
            </p>

        </section>
    """


# Render activity insights
def render_activity_insights(analytics):

    resume_panel = create_resume_summary(
        analytics
    )

    interview_panel = create_interview_summary(
        analytics
    )

    st.html(f"""
        <div class="rc-ua-insight-grid">

            {resume_panel}

            {interview_panel}

        </div>
    """)


# Render recommended career action
def render_next_action(analytics):

    action = analytics["next_action"]

    with st.container(
        key="analytics_next_action"
    ):

        st.html(f"""
            <div class="rc-ua-action">

                <div class="rc-ua-action-content">

                    <div class="rc-ua-action-label">
                        Recommended next step
                    </div>

                    <h3>
                        {safe(action["title"])}
                    </h3>

                    <p>
                        {safe(action["description"])}
                    </p>

                </div>

                <div class="rc-ua-action-icon">
                    ↗
                </div>

            </div>
        """)

        st.button(

            action["button"] + " ↗",

            key="analytics_recommended_action",

            type="primary",

            on_click=navigate_to,

            args=(action["page"],)
        )


# Main analytics dashboard
def render_analytics_dashboard(user_id):

    user = st.session_state.get("user")

    if not user or user["user_id"] != user_id:

        st.error(
            "Authentication required."
        )

        return

    response = fetch_analytics(
        user_id
    )

    if not response["success"]:

        st.warning(
            response["message"]
        )

        return

    analytics = response["analytics"]

    with st.container(
        key="unified_analytics"
    ):

        render_activity_metrics(
            analytics
        )

        render_activity_insights(
            analytics
        )

        render_next_action(
            analytics
        )