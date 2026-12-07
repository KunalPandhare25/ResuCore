from html import escape

import streamlit as st


# Display profile heading
def render_profile_header(profile):

    name = profile.get("name") or "Candidate profile"

    headline = (
        profile.get("headline")
        or "Professional information"
    )

    initials = "".join(
        word[0].upper()
        for word in name.split()[:2]
        if word
    )

    coverage = profile["coverage"]["percentage"]

    st.html(f"""
        <div class="rc-professional-hero">

            <div class="rc-professional-label">
                RESUCORE / PROFESSIONAL INTELLIGENCE
            </div>

            <div class="rc-professional-identity">

                <div class="rc-professional-avatar">
                    {escape(initials)}
                </div>

                <div>
                    <div class="rc-professional-name">
                        {escape(name)}
                    </div>

                    <div class="rc-professional-headline">
                        {escape(headline)}
                    </div>
                </div>

            </div>

            <div class="rc-profile-coverage-label">
                <span>Profile information coverage</span>
                <strong>{coverage}%</strong>
            </div>

            <div class="rc-profile-coverage-track">
                <div style="width:{coverage}%"></div>
            </div>

            <div class="rc-profile-coverage-caption">
                Detected information, not an ATS score.
            </div>

        </div>
    """)

    st.caption(
        "Automatically extracted profile. "
        "Review the information for accuracy."
    )


# Display profile metrics
def render_profile_metrics(profile):

    metrics = [
        (
            "Education",
            len(profile["education"])
        ),
        (
            "Experience groups",
            len(profile["experience"])
        ),
        (
            "Project groups",
            len(profile["projects"])
        ),
        (
            "Certification entries",
            len(profile["certifications"])
        )
    ]

    with st.container(key="profile_metrics"):

        columns = st.columns(4)

        for column, metric in zip(columns, metrics):

            with column:

                st.metric(
                    metric[0],
                    metric[1]
                )


# Display reusable information card
def render_information_card(title, subtitle=""):

    st.html(f"""
        <div class="rc-professional-card">

            <div class="rc-professional-card-title">
                {escape(title)}
            </div>

            <div class="rc-professional-card-subtitle">
                {escape(subtitle)}
            </div>

        </div>
    """)


# Display professional summary
def render_summary(profile):

    st.subheader("Professional summary")

    summary = profile.get("summary")

    if summary:

        st.html(f"""
            <div class="rc-professional-summary">
                {escape(summary)}
            </div>
        """)

    else:

        st.info(
            "No professional summary section was detected."
        )


# Display education
def render_education(profile):

    st.subheader("Education")

    education = profile["education"]

    if not education:

        st.info(
            "No education section was detected."
        )

        return

    for index, record in enumerate(
        education,
        start=1
    ):

        degree = (
            record["degree"]
            or "Unclassified qualification"
        )

        disciplines = ", ".join(
            record["disciplines"]
        )

        render_information_card(
            degree,
            disciplines or f"Education entry {index}"
        )

        for institution in record[
            "possible_institutions"
        ]:

            st.text(institution)

        years = record["years_mentioned"]

        if years:

            st.caption(
                "Years mentioned: " + ", ".join(years)
            )

        scores = record["academic_scores"]

        if scores:

            st.caption(
                "Academic scores: "
                + ", ".join(scores)
            )

        with st.expander(
            f"View education source {index}"
        ):

            st.text(record["source_text"])


# Display experience
def render_experience(profile):

    st.subheader("Professional experience")

    experience = profile["experience"]

    if not experience:

        st.info(
            "No work experience or internship "
            "section was detected. "
            "This is normal for many fresh graduates."
        )

        return

    for index, record in enumerate(
        experience,
        start=1
    ):

        heading = (
            record["possible_heading"]
            or f"Experience group {index}"
        )

        years = ", ".join(
            record["years_mentioned"]
        )

        render_information_card(
            heading,
            f"Years mentioned: {years}"
            if years
            else "Dates not identified"
        )

        if record["ongoing_mentioned"]:

            st.caption(
                "Ongoing activity may be indicated."
            )

        with st.expander(
            f"View experience source {index}"
        ):

            st.text(record["source_text"])


# Display project technology badges
def render_technology_chips(technologies):

    if not technologies:

        st.caption(
            "No technologies were recognized "
            "from the current skill dictionary."
        )

        return

    chips = "".join(
        f'<span class="rc-profile-tech-chip">'
        f'{escape(skill)}</span>'
        for skill in technologies
    )

    st.html(
        '<div class="rc-profile-tech-chips">'
        + chips
        + "</div>"
    )


# Display projects
def render_projects(profile):

    st.subheader("Project intelligence")

    projects = profile["projects"]

    if not projects:

        st.info(
            "No projects section was detected."
        )

        return

    for index, project in enumerate(
        projects,
        start=1
    ):

        title = (
            project["possible_title"]
            or f"Project content group {index}"
        )

        render_information_card(
            title,
            "Technologies mentioned in this group"
        )

        render_technology_chips(
            project["technologies_mentioned"]
        )

        with st.expander(
            f"View project source {index}"
        ):

            st.text(project["source_text"])


# Display list of extracted information
def render_extracted_list(title, items):

    st.subheader(title)

    if not items:

        st.caption(
            f"No {title.lower()} detected."
        )

        return

    entries = "".join(
        f'<div class="rc-profile-list-item">'
        f'<span>◇</span>'
        f'<div>{escape(item)}</div>'
        f'</div>'
        for item in items
    )

    st.html(
        '<div class="rc-profile-list">'
        + entries
        + "</div>"
    )


# Display profile coverage
def render_coverage(profile):

    st.subheader("Profile information coverage")

    coverage = profile["coverage"]

    items = []

    for label, detected in coverage["checks"].items():

        status_class = (
            "rc-coverage-detected"
            if detected
            else "rc-coverage-missing"
        )

        status = (
            "Detected"
            if detected
            else "Not detected"
        )

        symbol = "✓" if detected else "○"

        items.append(f"""
            <div class="rc-coverage-row">

                <div class="rc-coverage-field">

                    <span class="{status_class}">
                        {symbol}
                    </span>

                    <span>
                        {escape(label)}
                    </span>

                </div>

                <span class="{status_class}">
                    {status}
                </span>

            </div>
        """)

    st.html(
        '<div class="rc-coverage-card">'
        + "".join(items)
        + "</div>"
    )

    st.caption(
        "A missing section does not indicate a lack "
        "of ability or professional qualifications."
    )


# Main structured profile
def render_professional_profile(profile):

    render_profile_header(profile)

    render_profile_metrics(profile)

    overview, education, experience, projects, other = (
        st.tabs([
            "Profile overview",
            "Education",
            "Experience",
            "Projects",
            "Additional details"
        ])
    )

    with overview:

        render_summary(profile)

        render_coverage(profile)

    with education:

        render_education(profile)

    with experience:

        render_experience(profile)

    with projects:

        render_projects(profile)

    with other:

        render_extracted_list(
            "Certifications",
            profile["certifications"]
        )

        render_extracted_list(
            "Languages",
            profile["languages"]
        )

        render_extracted_list(
            "Achievements",
            profile["achievements"]
        )

        render_extracted_list(
            "Interests",
            profile["interests"]
        )