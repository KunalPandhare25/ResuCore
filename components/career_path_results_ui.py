import json

from html import escape

import streamlit as st

DIMENSION_LABELS = {
    "technical": "Technical skills",
    "professional": "Professional skills",
    "interests": "Career interests",
    "preferences": "Work preferences"
}


# Format nullable alignment score
def format_alignment(score):

    if score is None:
        return "N/A"

    return f"{score:g}%"


# Render career skill chips
def render_career_chips(
    values,
    variant="positive"
):

    if not values:

        st.caption("No indicators identified.")

        return

    variant = (
        "warning"
        if variant == "warning"
        else "positive"
    )

    chips = "".join(
        f'<span class="rc-cp-chip rc-cp-{variant}">'
        f'{escape(item)}</span>'
        for item in values
    )

    st.html(
        '<div class="rc-cp-chips">'
        + chips
        + "</div>"
    )


# Render ranked career card
def render_career_card(role, rank):

    score = role["score"]

    progress = score if score is not None else 0

    st.html(f"""
        <div class="rc-cp-career-card">

            <div class="rc-cp-career-layout">

                <div class="rc-cp-career-info">

                    <div class="rc-cp-rank">
                        CAREER PATH {rank:02d}
                    </div>

                    <div class="rc-cp-domain">
                        {escape(role["domain"])}
                    </div>

                    <div class="rc-cp-career-title">
                        {escape(role["title"])}
                    </div>

                    <p>
                        {escape(role["description"])}
                    </p>

                    <div class="rc-cp-rating">
                        {escape(role["rating"])}
                    </div>

                </div>

                <div class="rc-cp-ring"
                     style="--career-score:{progress}%">

                    <div class="rc-cp-ring-inner">

                        <strong>
                            {format_alignment(score)}
                        </strong>

                        <small>ALIGNMENT</small>

                    </div>

                </div>

            </div>

            <div class="rc-cp-card-footer">

                {escape(role["evaluation_type"].title())}
                evaluation ·
                {role["available_dimensions"]}/4 dimensions

            </div>

        </div>
    """)


# Render alignment breakdown
def render_dimension_breakdown(role):

    rows = []

    for key, label in DIMENSION_LABELS.items():

        score = role["dimensions"][key]

        progress = score if score is not None else 0

        rows.append(f"""
            <div class="rc-cp-dimension">

                <div class="rc-cp-dimension-top">

                    <span>{escape(label)}</span>

                    <strong>
                        {format_alignment(score)}
                    </strong>

                </div>

                <div class="rc-cp-track">

                    <div style="width:{progress}%">
                    </div>

                </div>

            </div>
        """)

    st.html(
        '<div class="rc-cp-breakdown">'
        + "".join(rows)
        + "</div>"
    )


# Render career details
def render_career_details(role):

    render_dimension_breakdown(role)

    left, right = st.columns(2)

    with left:

        st.markdown("**Recognized technical skills**")

        render_career_chips(
            role["technical"]["matched"]
        )

        st.markdown("**Matching career interests**")

        render_career_chips(
            role["interests"]["matched"]
        )

    with right:

        st.markdown("**Potential development areas**")

        render_career_chips(
            role["technical"]["missing"],
            "warning"
        )

        st.markdown("**Matching work preferences**")

        render_career_chips(
            role["preferences"]["matched"]
        )

    st.markdown("**Typical responsibilities**")

    render_career_items(
        role["responsibilities"]
    )

    st.html(f"""
        <div class="rc-cp-portfolio">

            <div class="rc-cp-eyebrow">
                PORTFOLIO PROJECT IDEA
            </div>

            <p>
                {escape(role["portfolio_idea"])}
            </p>

        </div>
    """)


# Render safe text cards
def render_career_items(items):

    if not items:

        st.caption("No additional recommendations.")

        return

    for item in items:

        st.html(f"""
            <div class="rc-cp-list-item">
                <span class="rc-cp-dot"></span>
                <span>{escape(item)}</span>
            </div>
        """)


# Render career prediction results
def render_career_predictions(result, scope):

    recommendations = result["recommendations"]

    st.subheader("Explore your career directions")

    st.caption(
        f'{result["total_roles_evaluated"]} career '
        "profiles evaluated using your selected information."
    )

    if not recommendations:

        st.info("No career recommendations available.")

        return

    for rank, role in enumerate(
        recommendations,
        start=1
    ):

        render_career_card(role, rank)

        with st.expander(
            f'Explore {role["title"]}'
        ):

            render_career_details(role)

    st.caption(result["disclaimer"])

    st.download_button(
        "Download career alignment report",
        data=json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        ),
        file_name="resucore_career_paths.json",
        mime="application/json",
        key=f"{scope}_prediction_download",
        use_container_width=True
    )

# Generate career intelligence chips
def build_guidance_chips(items, variant="positive"):

    if not items:
        return """
            <div class="rc-ci-empty">
                No additional items identified.
            </div>
        """

    return "".join(
        f"""
        <span class="rc-ci-chip rc-ci-chip-{variant}">
            {escape(item)}
        </span>
        """
        for item in items
    )


# Generate numbered activity items
def build_guidance_steps(items):

    if not items:
        return """
            <div class="rc-ci-empty">
                No additional activities identified.
            </div>
        """

    return "".join(
        f"""
        <div class="rc-ci-step">

            <div class="rc-ci-step-number">
                {index:02d}
            </div>

            <div class="rc-ci-step-text">
                {escape(item)}
            </div>

        </div>
        """
        for index, item in enumerate(items, start=1)
    )


# Generate career review items
def build_guidance_notes(items):

    if not items:
        return """
            <div class="rc-ci-empty">
                No additional considerations.
            </div>
        """

    return "".join(
        f"""
        <div class="rc-ci-note">

            <span class="rc-ci-note-dot"></span>

            <span>{escape(item)}</span>

        </div>
        """
        for item in items
    )
    
# Render personalized AI career intelligence
def render_ai_career_results(
    response,
    prediction,
    scope
):

    data = response["data"]

    role_lookup = {
        item["role_id"]: item
        for item in prediction["recommendations"]
    }

    recommendations = data["career_recommendations"]

    # Career intelligence header
    st.html(f"""
        <div class="rc-ci-hero">

            <div class="rc-ci-decoration"></div>

            <div class="rc-ci-eyebrow">
                ✦ PERSONALIZED CAREER INTELLIGENCE
            </div>

            <div class="rc-ci-hero-title">
                Find your direction.
                <span>Build your future.</span>
            </div>

            <div class="rc-ci-hero-description">
                {escape(data["career_overview"])}
            </div>

            <div class="rc-ci-hero-footer">

                <span>PERSONALIZED GUIDANCE</span>

                <span>✦</span>

                <span>
                    {len(recommendations)} CAREER DIRECTIONS
                </span>

            </div>

        </div>
    """)

    # Intelligence overview
    metrics = [
        (
            "CAREER DIRECTIONS",
            str(len(recommendations)),
            "Personalized recommendations"
        ),
        (
            "DEVELOPMENT STRATEGIES",
            str(len(data["transition_strategy"])),
            "Career transition opportunities"
        ),
        (
            "ACTION PLAN",
            "30 Days",
            "Practical next steps"
        )
    ]

    metric_cards = "".join(
        f"""
        <div class="rc-ci-metric">

            <div class="rc-ci-metric-label">
                {escape(label)}
            </div>

            <div class="rc-ci-metric-value">
                {escape(value)}
            </div>

            <div class="rc-ci-metric-description">
                {escape(description)}
            </div>

        </div>
        """
        for label, value, description in metrics
    )

    st.html(
        '<div class="rc-ci-metrics">'
        + metric_cards
        + '</div>'
    )

    guidance, strategy, action_plan = st.tabs([
        "Career guidance",
        "Transition strategy",
        "30-day action plan"
    ])

    # Personalized career guidance
    with guidance:

        st.subheader("Your recommended directions")

        st.caption(
            "Explore your strengths, potential "
            "development needs and practical next steps."
        )

        for rank, item in enumerate(
            recommendations,
            start=1
        ):

            role = role_lookup.get(
                item["role_id"], {}
            )

            title = role.get(
                "title",
                item["role_id"]
            )

            domain = role.get(
                "domain",
                "Career exploration"
            )

            alignment = format_alignment(
                role.get("score")
            )

            strengths = build_guidance_chips(
                item["strengths_to_build_on"],
                "positive"
            )

            development = build_guidance_chips(
                item["development_areas"],
                "warning"
            )

            first_steps = build_guidance_steps(
                item["first_steps"]
            )

            tradeoffs = build_guidance_notes(
                item["tradeoffs"]
            )

            st.html(f"""
                <div class="rc-ci-career">

                    <div class="rc-ci-career-header">

                        <div class="rc-ci-rank">
                            {rank:02d}
                        </div>

                        <div class="rc-ci-career-info">

                            <div class="rc-ci-label">
                                RECOMMENDED CAREER
                            </div>

                            <div class="rc-ci-career-title">
                                {escape(title)}
                            </div>

                            <div class="rc-ci-domain">
                                {escape(domain)}
                            </div>

                        </div>

                        <div class="rc-ci-score">

                            <strong>
                                {escape(alignment)}
                            </strong>

                            <small>ALIGNMENT</small>

                        </div>

                    </div>

                    <div class="rc-ci-divider"></div>

                    <div class="rc-ci-explanation">

                        <div class="rc-ci-section-title">
                            ✦ Why this career may fit
                        </div>

                        <p>
                            {escape(item["why_it_fits"])}
                        </p>

                    </div>

                    <div class="rc-ci-grid">

                        <div class="rc-ci-panel
                                    rc-ci-strength-panel">

                            <div class="rc-ci-panel-heading">

                                <div class="rc-ci-icon
                                            rc-ci-icon-positive">
                                    ✓
                                </div>

                                <div>
                                    <strong>
                                        Strengths to build on
                                    </strong>

                                    <small>
                                        Your existing foundations
                                    </small>
                                </div>

                            </div>

                            <div class="rc-ci-chips">
                                {strengths}
                            </div>

                        </div>

                        <div class="rc-ci-panel
                                    rc-ci-development-panel">

                            <div class="rc-ci-panel-heading">

                                <div class="rc-ci-icon
                                            rc-ci-icon-warning">
                                    ↗
                                </div>

                                <div>
                                    <strong>
                                        Development areas
                                    </strong>

                                    <small>
                                        Skills to explore and improve
                                    </small>
                                </div>

                            </div>

                            <div class="rc-ci-chips">
                                {development}
                            </div>

                        </div>

                    </div>

                    <div class="rc-ci-section">

                        <div class="rc-ci-section-title">
                            Your first steps
                        </div>

                        <div class="rc-ci-section-caption">
                            Turn your career interests into
                            practical progress.
                        </div>

                        {first_steps}

                    </div>

                    <div class="rc-ci-tradeoffs">

                        <div class="rc-ci-section-title">
                            Career considerations
                        </div>

                        <div class="rc-ci-section-caption">
                            Important tradeoffs to consider
                            before choosing this direction.
                        </div>

                        {tradeoffs}

                    </div>

                </div>
            """)

    # Career transition strategy
    with strategy:

        st.html(f"""
            <div class="rc-ci-content-card">

                <div class="rc-ci-label">
                    CAREER TRANSITION INTELLIGENCE
                </div>

                <div class="rc-ci-content-title">
                    Move forward with purpose.
                </div>

                <div class="rc-ci-section-caption">
                    Practical strategies for developing
                    your professional profile.
                </div>

                <div class="rc-ci-divider"></div>

                {build_guidance_steps(
                    data["transition_strategy"]
                )}

            </div>
        """)

        st.html(f"""
            <div class="rc-ci-content-card">

                <div class="rc-ci-label">
                    CAREER DECISION SUPPORT
                </div>

                <div class="rc-ci-content-title">
                    Questions worth exploring
                </div>

                <div class="rc-ci-section-caption">
                    Reflect on your priorities before
                    making important career decisions.
                </div>

                <div class="rc-ci-divider"></div>

                {build_guidance_notes(
                    data["decision_questions"]
                )}

            </div>
        """)

    # Personalized 30-day action plan
    with action_plan:

        st.html(f"""
            <div class="rc-ci-content-card">

                <div class="rc-ci-label">
                    YOUR NEXT 30 DAYS
                </div>

                <div class="rc-ci-content-title">
                    Small steps. Meaningful progress.
                </div>

                <div class="rc-ci-section-caption">
                    Follow these recommended activities
                    at a pace that suits your circumstances.
                </div>

                <div class="rc-ci-divider"></div>

                {build_guidance_steps(
                    data["next_30_days"]
                )}

            </div>
        """)

        if data["review_notes"]:

            st.html(f"""
                <div class="rc-ci-tradeoffs">

                    <div class="rc-ci-section-title">
                        Important considerations
                    </div>

                    {build_guidance_notes(
                        data["review_notes"]
                    )}

                </div>
            """)

    # AI generation information
    usage = response.get("usage", {})

    tokens = usage.get("total_tokens")

    token_display = (
        f"{tokens:,}"
        if isinstance(tokens, int)
        else "N/A"
    )

    model = escape(
        str(response.get("model", "Google Gemini"))
    )

    st.html(f"""
        <div class="rc-ci-generation-footer">

            <span>✦ AI-POWERED CAREER INTELLIGENCE</span>

            <span>{model}</span>

            <span>{token_display} tokens</span>

        </div>
    """)

    st.caption(response["disclaimer"])

    st.download_button(
        "Download career intelligence report",
        data=json.dumps(
            response,
            indent=4,
            ensure_ascii=False
        ),
        file_name="resucore_career_guidance.json",
        mime="application/json",
        key=f"{scope}_ai_download",
        use_container_width=True
    )