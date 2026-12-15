
import json

from html import escape

import streamlit as st


# Format nullable percentage
def format_percentage(value):

    if value is None:
        return "N/A"

    return f"{value:g}%"


# Render recognized skill chips
def render_gap_chips(
    skills,
    variant="neutral"
):

    if not skills:

        st.caption("No skills identified.")

        return

    if variant not in {
        "positive",
        "warning",
        "neutral"
    }:

        variant = "neutral"

    chips = "".join(
        f'<span class="rc-cg-chip '
        f'rc-cg-chip-{variant}">'
        f'{escape(skill)}</span>'
        for skill in skills
    )

    st.html(
        '<div class="rc-cg-chips">'
        + chips
        + "</div>"
    )


# Render career gap summary
def render_gap_summary(result):

    metrics = result["metrics"]

    coverage = metrics["coverage"]

    progress = coverage or 0

    st.html(f"""
        <div class="rc-cg-summary">

            <div class="rc-cg-label">
                TARGET OPPORTUNITY
            </div>

            <div class="rc-cg-summary-layout">

                <div>

                    <div class="rc-cg-job-title">
                        {escape(result["job_title"])}
                    </div>

                    <p>
                        {escape(result["company"])}
                    </p>

                    <small>
                        {escape(result["rating"])}
                    </small>

                </div>

                <div class="rc-cg-score">
                    {format_percentage(coverage)}
                    <small>Skill coverage</small>
                </div>

            </div>

            <div class="rc-cg-track">
                <div style="width:{progress}%"></div>
            </div>

        </div>
    """)

    with st.container(key="career_gap_metrics"):

        first, second, third = st.columns(3)

        with first:

            st.metric(
                "Recognized matching skills",
                metrics["matched_count"]
            )

        with second:

            st.metric(
                "Technical gaps",
                len(result["technical_gaps"])
            )

        with third:

            st.metric(
                "Professional gaps",
                len(result["professional_gaps"])
            )

    if coverage is None:

        st.info(
            "No recognized job skills are available "
            "for calculating skill coverage."
        )

    st.caption(result["disclaimer"])


# Render detailed skill analysis
def render_skill_gap_details(result):

    st.subheader("Your skill landscape")

    left, right = st.columns(2)

    with left:

        st.markdown(
            "**Recognized matching skills**"
        )

        render_gap_chips(
            result["matched_skills"],
            "positive"
        )

    with right:

        st.markdown(
            "**Potential technical gaps**"
        )

        render_gap_chips(
            result["technical_gaps"],
            "warning"
        )

        st.markdown(
            "**Potential professional gaps**"
        )

        render_gap_chips(
            result["professional_gaps"],
            "warning"
        )

        if result["other_gaps"]:

            st.markdown(
                "**Other skills to review**"
            )

            render_gap_chips(
                result["other_gaps"]
            )


# Render learning priority cards
def render_learning_priorities(result):

    st.subheader(
        "Suggested development priorities"
    )

    if not result["priorities"]:

        st.info(
            "No recognized skill gaps were identified. "
            "Review the full job requirements manually."
        )

        return

    for item in result["priorities"]:

        st.html(f"""
            <div class="rc-cg-priority">

                <div class="rc-cg-priority-top">

                    <div>

                        <strong>
                            {escape(item["skill"])}
                        </strong>

                        <small>
                            {escape(item["category"])}
                        </small>

                    </div>

                    <span>
                        {escape(item["priority"])}
                    </span>

                </div>

                <p>
                    {escape(item["recommendation"])}
                </p>

            </div>
        """)


# Render complete local gap analysis
def render_career_gap_results(
    result,
    scope
):

    render_gap_summary(result)

    skills_tab, priorities_tab = st.tabs([
        "Skill analysis",
        "Learning priorities"
    ])

    with skills_tab:

        render_skill_gap_details(result)

    with priorities_tab:

        render_learning_priorities(result)

    st.download_button(
        "Download career gap analysis",
        data=json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        ),
        file_name="resucore_career_gap.json",
        mime="application/json",
        key=f"{scope}_gap_download",
        use_container_width=True
    )


# Render safe text items
def render_roadmap_items(items):

    if not items:

        st.caption("No additional items.")

        return

    for item in items:

        st.html(f"""
            <div class="rc-cg-list-item">
                {escape(item)}
            </div>
        """)



# Render personalized learning roadmap
def render_learning_roadmap(response, scope):

    data = response["data"]

    preferences = response["preferences"]

    total_hours = sum(
        item["hours"]
        for item in data["weekly_plan"]
    )

    st.subheader("Your learning roadmap")

    st.html(f"""
        <div class="rc-roadmap-hero">

            <div class="rc-roadmap-eyebrow">
                ✦ PERSONALIZED DEVELOPMENT PLAN
            </div>

            <div class="rc-roadmap-title">
                Build. Practice. Demonstrate.
            </div>

            <div class="rc-roadmap-role">
                {escape(preferences["target_role"])}
            </div>

            <div class="rc-roadmap-description">
                {escape(data["overview"])}
            </div>

            <div class="rc-roadmap-hero-footer">
                {escape(preferences["learning_approach"])}
                · PERSONALIZED LEARNING JOURNEY
            </div>

        </div>
    """)

    # Roadmap statistics
    metrics = [
        (
            "DURATION",
            f'{preferences["duration_weeks"]} weeks',
            "Learning timeline"
        ),
        (
            "LEARNING BUDGET",
            f"{total_hours} hrs",
            "Planned study time"
        ),
        (
            "WEEKLY MILESTONES",
            str(len(data["weekly_plan"])),
            "Development checkpoints"
        )
    ]

    cards = "".join(
        f"""
        <div class="rc-roadmap-metric">
            <div class="rc-roadmap-metric-label">
                {escape(label)}
            </div>
            <div class="rc-roadmap-metric-value">
                {escape(value)}
            </div>
            <div class="rc-roadmap-metric-caption">
                {escape(caption)}
            </div>
        </div>
        """
        for label, value, caption in metrics
    )

    st.html(
        '<div class="rc-roadmap-metrics">'
        + cards
        + '</div>'
    )

    timeline, projects, outcomes = st.tabs([
        "Weekly roadmap",
        "Portfolio projects",
        "Success indicators"
    ])

    with timeline:

        st.subheader("Your learning journey")

        st.markdown("**Learning priorities**")

        render_roadmap_items(
            data["learning_priorities"]
        )

        for item in data["weekly_plan"]:

            topics = "".join(
                f'<span class="rc-roadmap-topic">'
                f'{escape(topic)}</span>'
                for topic in item["topics"]
            )

            st.html(f"""
                <div class="rc-roadmap-week">

                    <div class="rc-roadmap-week-header">

                        <div class="rc-roadmap-week-number">
                            {item["week"]:02d}
                        </div>

                        <div class="rc-roadmap-week-info">

                            <div class="rc-roadmap-label">
                                WEEK {item["week"]:02d}
                            </div>

                            <div class="rc-roadmap-week-title">
                                {escape(item["focus"])}
                            </div>

                        </div>

                        <div class="rc-roadmap-hours">
                            {item["hours"]} hours
                        </div>

                    </div>

                    <div class="rc-roadmap-divider"></div>

                    <div class="rc-roadmap-label">
                        TOPICS TO LEARN
                    </div>

                    <div class="rc-roadmap-topics">
                        {topics}
                    </div>

                    <div class="rc-roadmap-task">

                        <div class="rc-roadmap-task-title">
                            Practical task
                        </div>

                        <p>
                            {escape(item["practical_task"])}
                        </p>

                    </div>

                    <div class="rc-roadmap-checkpoint">

                        <div class="rc-roadmap-check-icon">
                            ✓
                        </div>

                        <div>

                            <div class="rc-roadmap-task-title">
                                Weekly checkpoint
                            </div>

                            <p>
                                {escape(item["checkpoint"])}
                            </p>

                        </div>

                    </div>

                </div>
            """)

    with projects:

        st.subheader("Recommended portfolio projects")

        render_roadmap_items(
            data["portfolio_projects"]
        )

    with outcomes:

        st.subheader("Measure your progress")

        render_roadmap_items(
            data["success_indicators"]
        )

        if data["review_notes"]:

            st.subheader("Important considerations")

            render_roadmap_items(
                data["review_notes"]
            )

    st.caption(response["disclaimer"])

    st.download_button(
        "Download learning roadmap",
        data=json.dumps(
            response,
            indent=4,
            ensure_ascii=False
        ),
        file_name="resucore_learning_roadmap.json",
        mime="application/json",
        key=f"{scope}_roadmap_download",
        use_container_width=True
    )
