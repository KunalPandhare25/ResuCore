
from html import escape

import streamlit as st

from components.profile_results_ui import (
    render_professional_profile
)
from services.resume_report_service import (
    build_resume_report_sections
)

from components.report_export_ui import (
    render_report_downloads
)

from services.ats_service import analyze_ats

from components.ats_results_ui import (
    render_ats_results
)


# Render intelligence heading
def render_intelligence_header():

    st.html("""

        <div class="rc-nlp-hero">

            <div class="rc-nlp-title">
                Your resume insights.
            </div>

            <div class="rc-resume-description">
                Review your ATS assessment, professional
                profile and detected skills.
            </div>

        </div>
    """)


# Render analysis metrics
def render_intelligence_metrics(result):

    metrics = [
        (
            "Total skills",
            result["total_skills"]
        ),
        (
            "Technical skills",
            len(result["technical_skills"])
        ),
        (
            "Soft skills",
            len(result["soft_skills"])
        ),
        (
            "Sections detected",
            result["total_sections"]
        )
    ]

    with st.container(key="resume_metrics_nlp"):

        columns = st.columns(4)

        for column, metric in zip(columns, metrics):

            with column:

                st.metric(
                    metric[0],
                    metric[1]
                )


# Render contact information
def render_contact_information(contacts):

    st.subheader("Contact information")

    with st.container(key="resume_contacts"):

        contact_fields = [
            (
                "Email address",
                contacts["emails"]
            ),
            (
                "Phone number",
                contacts["phone_numbers"]
            ),
            (
                "LinkedIn",
                contacts["linkedin"]
            ),
            (
                "GitHub",
                contacts["github"]
            )
        ]

        columns = st.columns(2)

        for index, (label, values) in enumerate(
            contact_fields
        ):

            with columns[index % 2]:

                value = (
                    ", ".join(values)
                    if values
                    else "Not detected"
                )

                st.html(f"""
                    <div class="rc-contact-card">

                        <div class="rc-contact-label">
                            {escape(label)}
                        </div>

                        <div class="rc-contact-value">
                            {escape(value)}
                        </div>

                    </div>
                """)

        other_links = [
            link for link in contacts["links"]
            if link not in contacts["linkedin"]
            and link not in contacts["github"]
        ]

        if other_links:

            with st.expander("Other detected links"):

                for link in other_links:
                    st.text(link)


# Render categorized skills
def render_skill_intelligence(result):

    st.subheader("Skill intelligence")

    skills = result["categorized_skills"]

    if not skills:

        st.info(
            "No skills from the current knowledge "
            "base were detected."
        )

        return

    with st.container(key="resume_skills"):

        for category, category_skills in skills.items():

            chips = "".join(
                f'<span class="rc-skill-chip">'
                f'{escape(skill)}</span>'
                for skill in category_skills
            )

            st.html(f"""
                <div class="rc-skill-category">

                    <div class="rc-skill-heading">

                        <strong>
                            {escape(category)}
                        </strong>

                        <small>
                            {len(category_skills)} identified
                        </small>

                    </div>

                    <div class="rc-skill-chips">
                        {chips}
                    </div>

                </div>
            """)


# Render skill distribution
def render_skill_distribution(result):

    skills = {
        category: values
        for category, values
        in result["categorized_skills"].items()
        if values
    }

    if not skills:
        return

    st.subheader("Skill distribution")

    st.caption(
        "Bar lengths are relative to the category "
        "with the most detected skills."
    )

    maximum = max(
        len(values)
        for values in skills.values()
    )

    sorted_categories = sorted(
        skills.items(),
        key=lambda item: len(item[1]),
        reverse=True
    )

    bars = []

    for category, values in sorted_categories:

        count = len(values)

        percentage = count / maximum * 100

        bars.append(f"""
            <div class="rc-distribution-item">

                <div class="rc-distribution-label">

                    <span>
                        {escape(category)}
                    </span>

                    <strong>
                        {count}
                    </strong>

                </div>

                <div class="rc-distribution-track">

                    <div style="width:{percentage}%">
                    </div>

                </div>

            </div>
        """)

    st.html(
        '<div class="rc-distribution-card">'
        + "".join(bars)
        + "</div>"
    )


# Render detected sections
def render_detected_sections(result):

    st.subheader("Detected resume sections")

    sections = result["sections"]

    detected = {
        name: content
        for name, content in sections.items()
        if name != "header"
    }

    if not detected:

        st.info(
            "Standard section headings could not "
            "be identified in this resume."
        )

        return

    for name, content in detected.items():

        label = name.replace(
            "_",
            " "
        ).title()

        with st.expander(f"✓ {label}"):

            st.text(content)


# Render text statistics
def render_text_statistics(result):

    st.subheader("Text processing statistics")

    stats = result["statistics"]

    columns = st.columns(2)

    with columns[0]:

        st.metric(
            "NLP tokens",
            stats["token_count"]
        )

        st.metric(
            "Unique meaningful words",
            stats["unique_words"]
        )

    with columns[1]:

        st.metric(
            "Meaningful words",
            stats["meaningful_word_count"]
        )

        st.metric(
            "Text lines",
            stats["line_count"]
        )


# Main intelligence results
def render_intelligence_results(result):

    render_intelligence_header()

    render_intelligence_metrics(result)

    ats_result = result.get("ats_analysis")

    if not ats_result or not ats_result.get("success"):

        ats_result = analyze_ats(result)

    report = dict(result)

    report["ats_analysis"] = ats_result

    ats_tab, profile_tab, overview, skills, sections, text = (
        st.tabs([
            "ATS analysis",
            "Profile",
            "Overview",
            "Skills",
            "Sections",
            "Resume text"
        ])
    )

    with ats_tab:

        render_ats_results(
            ats_result
        )

    with profile_tab:

        profile = result.get(
            "professional_profile"
        )

        if profile:

            render_professional_profile(
                profile
            )

        else:

            st.info(
                "Run resume analysis again to "
                "generate your professional profile."
            )

    with overview:

        render_contact_information(
            result["contacts"]
        )

        render_skill_distribution(result)

    with skills:

        render_skill_intelligence(result)

    with sections:

        render_detected_sections(result)

    with text:

        render_text_statistics(result)

        st.subheader("Cleaned resume text")

        st.text_area(
            "Processed text",
            value=result["cleaned_text"],
            height=350,
            disabled=True,
            key="processed_resume_text"
        )

    render_report_downloads(
        title="Resume Intelligence Report",
        subtitle="Professional profile and ATS compatibility analysis",
        sections=build_resume_report_sections(report),
        scope="download_nlp_report",
        file_stem="resucore_analysis",
        json_data=report
    )