
from html import escape

import streamlit as st


# Render final compatibility score
def render_compatibility_header(result):

    compatibility = result.get(
        "compatibility", {}
    )

    score = compatibility.get("score")

    display_score = (
        "N/A"
        if score is None
        else f"{score:g}%"
    )

    progress = score if score is not None else 0

    evaluation = compatibility.get(
        "evaluation_type",
        "insufficient"
    )

    st.html(f"""
        <div class="rc-compat-hero">

            <div class="rc-compat-eyebrow">
                RESUCORE / CAREER INTELLIGENCE
            </div>

            <div class="rc-compat-layout">

                <div class="rc-compat-ring"
                     style="--compat-score:{progress}%">

                    <div class="rc-compat-ring-inner">

                        <strong>{display_score}</strong>

                        <small>COMPATIBILITY</small>

                    </div>

                </div>

                <div class="rc-compat-info">

                    <div class="rc-compat-rating">
                        {escape(compatibility.get(
                            "rating",
                            "Insufficient information"
                        ))}.
                    </div>

                    <div class="rc-compat-job">
                        {escape(result["job_title"])}
                    </div>

                    <div class="rc-compat-company">
                        {escape(result["company"])}
                    </div>

                    <div class="rc-compat-status">
                        {escape(evaluation.title())}
                        evaluation ·
                        {compatibility.get(
                            "available_engines", 0
                        )}/3 engines available
                    </div>

                </div>

            </div>

        </div>
    """)

    st.caption(
        compatibility.get("disclaimer", "")
    )

    if evaluation == "partial":

        st.info(
            "Partial evaluation: available engine "
            "weights have been redistributed."
        )

    elif evaluation == "insufficient":

        st.info(
            "At least two valid matching scores "
            "are needed for overall compatibility."
        )


# Render engine contributions
def render_engine_contributions(compatibility):

    st.subheader("Compatibility methodology")

    rows = []

    for item in compatibility["breakdown"]:

        score = item["score"]

        display_score = (
            "N/A"
            if score is None
            else f"{score:g}%"
        )

        weight = (
            item["effective_weight"] * 100
        )

        rows.append(f"""
            <div class="rc-compat-engine">

                <div class="rc-compat-engine-top">

                    <strong>
                        {escape(item["label"])}
                    </strong>

                    <span>{display_score}</span>

                </div>

                <div class="rc-compat-track">

                    <div style="width:{score or 0}%">
                    </div>

                </div>

                <div class="rc-compat-engine-meta">

                    <span>
                        Effective weight: {weight:.2f}%
                    </span>

                    <span>
                        Contribution:
                        {item["contribution"]:.2f} pts
                    </span>

                </div>

            </div>
        """)

    st.html(
        '<div class="rc-compat-panel">'
        + "".join(rows)
        + "</div>"
    )


# Render skill chips
def render_gap_chips(skills):

    if not skills:

        st.caption("No skill gaps detected.")

        return

    chips = "".join(

        f'<span class="rc-compat-chip">'
        f'{escape(skill)}</span>'

        for skill in skills
    )

    st.html(
        '<div class="rc-compat-chips">'
        + chips
        + "</div>"
    )


# Render skill gap intelligence
def render_compatibility_gaps(compatibility):

    gaps = compatibility["skill_gaps"]

    st.subheader("Skill gap intelligence")

    left, right = st.columns(2)

    with left:

        st.metric(
            "Technical skill gaps",
            gaps["technical_gap_count"]
        )

        render_gap_chips(
            gaps["technical_gaps"]
        )

    with right:

        st.metric(
            "Professional skill gaps",
            gaps["soft_gap_count"]
        )

        render_gap_chips(
            gaps["soft_gaps"]
        )

    st.caption(
        "These skills were not detected in the "
        "resume. Verify them before making changes."
    )


# Render compatibility recommendations
def render_compatibility_recommendations(
    compatibility
):

    st.subheader("Your next steps")

    for item in compatibility["recommendations"]:

        priority = item["priority"]

        st.html(f"""
            <div class="rc-compat-recommendation">

                <div class="rc-compat-priority">
                    {escape(priority.title())} priority
                </div>

                <strong>
                    {escape(item["title"])}
                </strong>

                <p>
                    {escape(item["message"])}
                </p>

            </div>
        """)

        if item.get("skills"):

            render_gap_chips(
                item["skills"]
            )


# Render complete compatibility information
def render_compatibility_details(result):

    compatibility = result.get(
        "compatibility"
    )

    if not compatibility:

        st.info(
            "Compatibility analysis is unavailable."
        )

        return

    if "breakdown" not in compatibility:

        st.info(
            "Run the comparison again."
        )

        return

    methodology, gaps, recommendations = (
        st.tabs([
            "Scoring methodology",
            "Skill gaps",
            "Next steps"
        ])
    )

    with methodology:

        render_engine_contributions(
            compatibility
        )

    with gaps:

        render_compatibility_gaps(
            compatibility
        )

    with recommendations:

        render_compatibility_recommendations(
            compatibility
        )
