from html import escape

import streamlit as st

from services.career_progress_service import (
    fetch_roadmap_progress,
    set_week_completion
)


# Render progress statistics
def render_progress_summary(progress):

    percentage = progress["percentage"]

    st.html(f"""
        <div class="rc-ch-progress-hero">

            <div class="rc-ch-eyebrow">
                ✦ YOUR DEVELOPMENT JOURNEY
            </div>

            <div class="rc-ch-hero-title">
                Every milestone moves you forward.
            </div>

            <div class="rc-ch-progress-top">

                <strong>{percentage:g}%</strong>

                <span>
                    {progress["completed_weeks"]}
                    of {progress["total_weeks"]}
                    milestones completed
                </span>

            </div>

            <div class="rc-ch-progress-track">

                <div style="width:{percentage}%"></div>

            </div>

        </div>
    """)

    metrics = [

        (
            "COMPLETED",
            (
                f'{progress["completed_weeks"]} / '
                f'{progress["total_weeks"]}'
            ),
            "Weekly milestones"
        ),

        (
            "PLANNED HOURS",
            (
                f'{progress["completed_planned_hours"]} / '
                f'{progress["total_planned_hours"]}'
            ),
            "Hours associated with completed milestones"
        ),

        (
            "REMAINING",
            str(progress["remaining_weeks"]),
            "Milestones to complete"
        )
    ]

    cards = "".join(
        f"""
        <div class="rc-ch-metric">

            <div class="rc-ch-label">
                {escape(label)}
            </div>

            <strong>{escape(value)}</strong>

            <small>{escape(description)}</small>

        </div>
        """
        for label, value, description in metrics
    )

    st.html(
        '<div class="rc-ch-metrics">'
        + cards
        + "</div>"
    )


# Render next learning milestone
def render_next_milestone(progress):

    milestone = progress["next_milestone"]

    if milestone is None:

        if progress["fully_completed"]:

            st.success(
                "You have marked all roadmap "
                "milestones as completed."
            )

        return

    st.html(f"""
        <div class="rc-ch-next">

            <div class="rc-ch-label">
                NEXT MILESTONE
            </div>

            <strong>
                Week {milestone["week"]:02d} —
                {escape(milestone["focus"])}
            </strong>

            <p>
                {milestone["hours"]} planned study hours
            </p>

        </div>
    """)


# Update a weekly milestone
def handle_week_update(
    user_id,
    report_id,
    week,
    widget_key
):

    completed = st.session_state[widget_key]

    response = set_week_completion(
        user_id,
        report_id,
        week,
        completed
    )

    if not response["success"]:

        st.session_state[widget_key] = not completed

        st.session_state[
            f"roadmap_error_{report_id}"
        ] = response["message"]


# Render interactive roadmap progress
def render_roadmap_progress(
    user_id,
    report_id
):

    response = fetch_roadmap_progress(
        user_id,
        report_id
    )

    if not response["success"]:

        st.error(response["message"])

        return

    progress = response["progress"]

    error = st.session_state.pop(
        f"roadmap_error_{report_id}",
        None
    )

    if error:

        st.error(error)

    render_progress_summary(progress)

    render_next_milestone(progress)

    st.subheader("Your weekly milestones")

    st.caption(
        "Mark a milestone as completed only after "
        "reviewing its topics, practical task "
        "and checkpoint."
    )

    for item in progress["milestones"]:

        week = item["week"]

        scope = (
            f"roadmap_{user_id}_{report_id}_{week}"
        )

        status = (
            "Completed"
            if item["completed"]
            else "Pending"
        )

        variant = (
            "complete"
            if item["completed"]
            else "pending"
        )

        topics = "".join(
            f'<span class="rc-ch-chip">'
            f'{escape(topic)}</span>'
            for topic in item["topics"]
        )

        with st.container(
            key=f"{scope}_milestone"
        ):

            st.html(f"""
                <div class="rc-ch-week">

                    <div class="rc-ch-week-header">

                        <div class="rc-ch-week-number">
                            {week:02d}
                        </div>

                        <div class="rc-ch-week-info">

                            <div class="rc-ch-label">
                                WEEK {week:02d}
                            </div>

                            <strong>
                                {escape(item["focus"])}
                            </strong>

                            <small>
                                {item["hours"]} planned hours
                            </small>

                        </div>

                        <span class="rc-ch-status
                                     rc-ch-{variant}">
                            {status}
                        </span>

                    </div>

                    <div class="rc-ch-chips">

                        {topics}

                    </div>

                </div>
            """)

            with st.expander("Explore milestone"):

                st.markdown("**Practical task**")

                st.text(item["practical_task"])

                st.markdown("**Weekly checkpoint**")

                st.text(item["checkpoint"])

            widget_key = f"{scope}_completed"

            st.session_state[widget_key] = item["completed"]

            st.checkbox(

                "Mark milestone as completed",

                key=widget_key,

                on_change=handle_week_update,

                args=(
                    user_id,
                    report_id,
                    week,
                    widget_key
                )
            )

    st.caption(
        "Progress is self-reported and does not "
        "independently verify skill mastery or "
        "actual study hours."
    )