
from html import escape

import streamlit as st


# Display overall ATS score
def render_ats_header(result):

    score = result["score"]

    rating = escape(
        result["rating"]
    )

    st.html(f"""
        <div class="rc-ats-hero">

            <div class="rc-ats-label">
                RESUCORE / ATS INTELLIGENCE
            </div>

            <div class="rc-ats-hero-content">

                <div class="rc-ats-ring"
                     style="--ats-score: {score}%">

                    <div class="rc-ats-ring-inner">

                        <div class="rc-ats-score">
                            {score}
                        </div>

                        <div class="rc-ats-score-caption">
                            OUT OF 100
                        </div>

                    </div>

                </div>

                <div class="rc-ats-hero-info">

                    <div class="rc-ats-rating">
                        {rating}.
                    </div>

                    <div class="rc-ats-description">
                        Understand your resume's structure,
                        content quality and readability.
                    </div>

                    <div class="rc-ats-version">
                        RESUCORE SCORING ENGINE V{result["version"]}
                    </div>

                </div>

            </div>

        </div>
    """)

    st.caption(result["disclaimer"])


# Display ATS metrics
def render_ats_metrics(result):

    metrics = [

        (
            "Checks passed",
            f"{result['passed_checks']}/{result['total_checks']}"
        ),

        (
            "Improvements",
            result["improvement_count"]
        ),

        (
            "Priority issues",
            result["priority_issues"]
        )
    ]

    with st.container(key="ats_metrics"):

        columns = st.columns(3)

        for column, metric in zip(
            columns,
            metrics
        ):

            with column:

                st.metric(
                    metric[0],
                    metric[1]
                )


# Display score breakdown
def render_ats_breakdown(result):

    st.subheader("Score breakdown")

    items = []

    for category in result["categories"]:

        score = category["score"]

        maximum = category["max_score"]

        percentage = (
            score / maximum * 100
        )

        items.append(f"""
            <div class="rc-ats-breakdown-item">

                <div class="rc-ats-breakdown-label">

                    <span>
                        {escape(category["name"])}
                    </span>

                    <strong>
                        {score}/{maximum}
                    </strong>

                </div>

                <div class="rc-ats-progress-track">

                    <div style="width:{percentage}%">
                    </div>

                </div>

            </div>
        """)

    st.html(
        '<div class="rc-ats-breakdown-card">'
        + "".join(items)
        + "</div>"
    )


# Display individual check results
def render_ats_checks(result):

    st.subheader("Detailed resume checks")

    for category in result["categories"]:

        label = (
            f"{category['name']} · "
            f"{category['score']}/{category['max_score']}"
        )

        with st.expander(label):

            for check in category["checks"]:

                passed = (
                    check["status"] == "passed"
                )

                status_class = (
                    "rc-ats-check-passed"
                    if passed
                    else "rc-ats-check-improve"
                )

                symbol = "✓" if passed else "!"

                message = (

                    "Check passed."

                    if passed

                    else check["recommendation"]
                )

                st.html(f"""
                    <div class="rc-ats-check-row">

                        <div class="{status_class}">
                            {symbol}
                        </div>

                        <div class="rc-ats-check-info">

                            <strong>
                                {escape(check["name"])}
                            </strong>

                            <small>
                                {escape(message)}
                            </small>

                        </div>

                        <div class="rc-ats-check-points">
                            {check["score"]}/{check["max_score"]}
                        </div>

                    </div>
                """)


# Display improvement recommendations
def render_ats_recommendations(result):

    st.subheader("Improvement recommendations")

    recommendations = result[
        "recommendations"
    ]

    if not recommendations:

        st.success(
            "Your resume passed all current ResuCore checks."
        )

        return

    for item in recommendations:

        priority = item["priority"]

        priority_class = (
            f"rc-ats-priority-{priority}"
        )

        st.html(f"""
            <div class="rc-ats-recommendation">

                <div class="rc-ats-recommendation-top">

                    <span class="{priority_class}">
                        {escape(priority.title())} priority
                    </span>

                    <small>
                        {item["points_available"]} available points
                    </small>

                </div>

                <div class="rc-ats-recommendation-title">
                    {escape(item["issue"])}
                </div>

                <div class="rc-ats-recommendation-message">
                    {escape(item["message"])}
                </div>

                <div class="rc-ats-recommendation-category">
                    {escape(item["category"])}
                </div>

            </div>
        """)


# Display content insights
def render_ats_content_insights(result):

    st.subheader("Content insights")

    content = next(

        category

        for category in result["categories"]

        if category["name"] == "Content quality"
    )

    details = content.get(
        "details",
        {}
    )

    verbs = details.get(
        "action_verbs",
        []
    )

    achievements = details.get(
        "quantified_achievements",
        []
    )

    st.markdown("**Detected action verbs**")

    if verbs:

        chips = "".join(

            f'<span class="rc-skill-chip">'
            f'{escape(verb.title())}</span>'

            for verb in verbs
        )

        st.html(
            '<div class="rc-skill-chips">'
            + chips
            + "</div>"
        )

    else:

        st.caption(
            "No action verbs from the current dictionary detected."
        )

    st.markdown(
        "**Possible measurable achievements**"
    )

    if achievements:

        for achievement in achievements:

            st.text(achievement)

    else:

        st.caption(
            "No measurable achievement patterns detected."
        )

    st.metric(
        "Repeated content lines",
        details.get("repeated_lines", 0)
    )

    st.caption(
        "Detected patterns require manual verification."
    )


# Main ATS results component
def render_ats_results(result):

    if not result or not result.get("success"):

        st.info(
            "Complete your professional profile analysis first."
        )

        return

    render_ats_header(result)

    render_ats_metrics(result)

    overview, checks, recommendations, insights = (
        st.tabs([
            "Score breakdown",
            "Detailed checks",
            "Recommendations",
            "Content insights"
        ])
    )

    with overview:

        render_ats_breakdown(result)

    with checks:

        render_ats_checks(result)

    with recommendations:

        render_ats_recommendations(result)

    with insights:

        render_ats_content_insights(result)
