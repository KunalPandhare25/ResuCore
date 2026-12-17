                        
import json
from html import escape

import streamlit as st

from components.similarity_results_ui import (
    render_similarity_scores,
    render_similarity_results
)

from components.compatibility_results_ui import (
    render_compatibility_header,
    render_compatibility_details
)

from services.compatibility_service import (
    build_compatibility_intelligence
)



# Format percentage
def format_percentage(value):

    if value is None:
        return "N/A"

    return f"{value:g}%"


# Render matching score
def render_match_header(result):

    percentage = result["keyword_match"]

    score = percentage if percentage is not None else 0

    display_score = format_percentage(percentage)

    st.html(f"""
        <div class="rc-match-result-hero">

            <div class="rc-match-eyebrow">
                RESUCORE / JOB INTELLIGENCE
            </div>

            <div class="rc-match-score-layout">

                <div class="rc-match-ring"
                     style="--match-score:{score}%">

                    <div class="rc-match-ring-inner">

                        <strong>
                            {display_score}
                        </strong>

                        <small>
                            KEYWORD MATCH
                        </small>

                    </div>

                </div>

                <div class="rc-match-score-info">

                    <div class="rc-match-rating">
                        {escape(result["rating"])}.
                    </div>

                    <div class="rc-match-result-job">
                        {escape(result["job_title"])}
                        ·
                        {escape(result["company"])}
                    </div>

                    <div class="rc-match-result-description">
                        Your resume mentions
                        {result["overall"]["matched_count"]}
                        of
                        {result["overall"]["job_skill_count"]}
                        recognized job skills.
                    </div>

                </div>

            </div>

        </div>
    """)

    st.caption(result["disclaimer"])


# Render matching metrics
def render_match_metrics(result):

    overall = result["overall"]

    metrics = [
        ("Job skills", overall["job_skill_count"]),
        ("Matching skills", overall["matched_count"]),
        ("Skills not detected", overall["missing_count"]),
        ("Additional skills", len(overall["additional_skills"]))
    ]

    with st.container(key="match_metrics"):

        columns = st.columns(4)

        for column, metric in zip(columns, metrics):

            with column:

                st.metric(
                    metric[0],
                    metric[1]
                )


# Render skill chips
def render_match_chips(skills, variant="neutral"):

    if not skills:

        st.caption("No skills to display.")
        return

    chips = "".join(

        f'<span class="rc-match-chip '
        f'rc-match-chip-{variant}">'
        f'{escape(skill)}</span>'

        for skill in skills
    )

    st.html(
        '<div class="rc-match-chips">'
        + chips
        + "</div>"
    )


# Render skill comparison
def render_skill_comparison(result):

    overall = result["overall"]

    st.subheader("Matching skills")

    st.caption(
        "Skills mentioned in both your resume "
        "and the job description."
    )

    render_match_chips(
        overall["matched_skills"],
        "matched"
    )

    st.divider()

    st.subheader("Skills not detected in resume")

    st.caption(
        "Job skills that our engine could not "
        "identify in your resume."
    )

    render_match_chips(
        overall["missing_skills"],
        "missing"
    )

    st.divider()

    st.subheader("Additional resume skills")

    st.caption(
        "Other skills in your resume that were "
        "not detected in this job description."
    )

    render_match_chips(
        overall["additional_skills"]
    )


# Render technical and soft skill alignment
def render_match_breakdown(result):

    st.subheader("Skill alignment breakdown")

    left, right = st.columns(2)

    with left:

        st.metric(
            "Technical skill match",
            format_percentage(
                result["technical"]["percentage"]
            )
        )

    with right:

        st.metric(
            "Soft skill match",
            format_percentage(
                result["soft"]["percentage"]
            )
        )

    st.subheader("Category-wise comparison")

    categories = result["categories"]

    if not categories:

        st.info(
            "No recognized job skill categories."
        )

        return

    for category in categories:

        percentage = category["percentage"] or 0

        st.html(f"""
            <div class="rc-match-category">

                <div class="rc-match-category-top">

                    <strong>
                        {escape(category["category"])}
                    </strong>

                    <span>
                        {category["matched_count"]}/
                        {category["job_skill_count"]}
                    </span>

                </div>

                <div class="rc-match-progress">

                    <div style="width:{percentage}%">
                    </div>

                </div>

            </div>
        """)

        with st.expander(
            f"View {category['category']} details"
        ):

            st.markdown("**Matching skills**")

            render_match_chips(
                category["matched_skills"],
                "matched"
            )

            st.markdown("**Skills not detected**")

            render_match_chips(
                category["missing_skills"],
                "missing"
            )


# Render extracted job information
def render_job_information(result, key_prefix="match"):

    job = result["job_analysis"]

    st.subheader("Job information")

    left, right = st.columns(2)

    with left:

        st.metric(
            "Description words",
            job["word_count"]
        )

    with right:

        st.metric(
            "Recognized skills",
            job["total_skills"]
        )

    st.markdown("**Experience mentions**")

    if job["experience_mentions"]:

        for mention in job["experience_mentions"]:
            st.text(mention)

    else:

        st.caption(
            "No supported experience pattern detected."
        )

    st.markdown("**Qualification mentions**")

    if job["qualification_mentions"]:

        render_match_chips(
            job["qualification_mentions"]
        )

    else:

        st.caption(
            "No recognized qualification mentions."
        )

    with st.expander("View processed job description"):

        st.text_area(
            "Job description content",
            value=job["cleaned_text"],
            height=300,
            disabled=True,
            key=f"{key_prefix}_processed_job_description"
        )


# Render recommendations
def render_match_recommendations(result):

    st.subheader("Recommended next steps")

    for item in result["recommendations"]:

        st.html(f"""
            <div class="rc-match-recommendation">

                <div class="rc-match-recommendation-title">
                    {escape(item["title"])}
                </div>

                <div class="rc-match-recommendation-text">
                    {escape(item["message"])}
                </div>

            </div>
        """)

        if item.get("skills"):

            render_match_chips(
                item["skills"]
            )



# Main matching results
def render_match_results(result, key_prefix="match"):

    result = dict(result)

    if not result.get("compatibility"):

        result["compatibility"] = (
            build_compatibility_intelligence(result)
        )

    render_compatibility_header(result)

    render_similarity_scores(result)

    render_match_metrics(result)

    (
        compatibility,
        comparison,
        breakdown,
        intelligence,
        job,
        recommendations

    ) = st.tabs([
        "Compatibility",
        "Skill comparison",
        "Match breakdown",
        "Text intelligence",
        "Job information",
        "Recommendations"
    ])

    with compatibility:

        render_compatibility_details(result)

    with comparison:

        render_skill_comparison(result)

    with breakdown:

        render_match_breakdown(result)

    with intelligence:

        render_similarity_results(result)

    with job:

        render_job_information(
            result,
            key_prefix=key_prefix
        )

    with recommendations:

        render_match_recommendations(result)

    st.download_button(
        "Download complete compatibility report",
        data=json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        ),
        file_name="resucore_job_match.json",
        mime="application/json",
        use_container_width=True,
        key=f"{key_prefix}_download"
    )
