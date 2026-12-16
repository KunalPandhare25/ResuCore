from html import escape

import streamlit as st

from services.interview_service import (
    INTERVIEW_TYPES,
    INTERVIEW_DIFFICULTIES,
    QUESTION_COUNTS,
    CONTEXT_SOURCES,
    prepare_manual_interview_context,
    prepare_resume_interview_context,
    prepare_job_interview_context,
    prepare_interview_payload
)

from services.resume_history_service import (
    fetch_history,
    fetch_analysis
)

from services.match_history_service import (
    fetch_match_history,
    fetch_match
)


# Render interview introduction
def render_interview_header():

    st.html("""
        <div class="rc-iv-hero">

            <div class="rc-iv-decoration"></div>

            <div class="rc-iv-eyebrow">
                04 / INTERVIEW INTELLIGENCE
            </div>

            <div class="rc-iv-hero-title">
                Preparation meets
                <span>opportunity.</span>
            </div>

            <p>
                Build confidence through personalized
                interview questions, practical preparation
                and intelligent feedback.
            </p>

            <div class="rc-iv-hero-footer">
                ✦ AI-POWERED INTERVIEW PREPARATION
            </div>

        </div>
    """)


# Render interview workflow
def render_interview_workflow():

    stages = [
        (
            "01",
            "Configure",
            "Personalize your interview"
        ),
        (
            "02",
            "Practice",
            "Develop your interview answers"
        ),
        (
            "03",
            "Improve",
            "Identify your development areas"
        )
    ]

    cards = "".join(

        f"""
        <div class="rc-iv-stage">

            <div class="rc-iv-stage-number">
                {number}
            </div>

            <strong>{escape(title)}</strong>

            <small>{escape(description)}</small>

        </div>
        """

        for number, title, description in stages
    )

    st.html(
        '<div class="rc-iv-stages">'
        + cards
        + "</div>"
    )


# Render manual context setup
def render_manual_context(scope):

    skills_text = st.text_area(

        "Your relevant skills",

        placeholder=(
            "Python, React.js, SQL, REST API, Git"
        ),

        max_chars=2000,

        height=100,

        key=f"{scope}_manual_skills"
    )

    background = st.text_area(

        "Professional or academic background",

        placeholder=(
            "B.E. graduate with practical experience "
            "building Python and web development projects."
        ),

        max_chars=1500,

        height=120,

        key=f"{scope}_manual_background"
    )

    skills = [
        skill.strip()
        for skill in skills_text.split(",")
        if skill.strip()
    ]

    return prepare_manual_interview_context(
        skills=skills,
        experience=background
    )


# Select a saved resume
def render_resume_context(
    user_id,
    scope
):

    response = fetch_history(user_id)

    if not response["success"]:

        st.error(response["message"])

        return None

    records = response["records"]

    if not records:

        st.info(
            "Save a resume analysis before "
            "starting a resume-based interview."
        )

        return None

    options = {
        record["analysis_id"]: (
            f'{record["file_name"]} '
            f'· #{record["analysis_id"]}'
        )
        for record in records
    }

    analysis_id = st.selectbox(

        "Select your saved resume",

        options=list(options),

        format_func=lambda value: options[value],

        key=f"{scope}_resume_selection"
    )

    response = fetch_analysis(
        user_id,
        analysis_id
    )

    if not response["success"]:

        st.error(response["message"])

        return None

    return prepare_resume_interview_context(
        response["record"]["analysis_json"]
    )


# Select a saved job comparison
def render_job_context(
    user_id,
    scope
):

    response = fetch_match_history(
        user_id
    )

    if not response["success"]:

        st.error(response["message"])

        return None

    records = response["records"]

    if not records:

        st.info(
            "Save a job comparison before "
            "starting a job-specific interview."
        )

        return None

    options = {
        record["match_id"]: (
            f'{record["job_title"]} · '
            f'{record["company"]}'
            f' · #{record["match_id"]}'
        )
        for record in records
    }

    match_id = st.selectbox(

        "Select target job opportunity",

        options=list(options),

        format_func=lambda value: options[value],

        key=f"{scope}_job_selection"
    )

    response = fetch_match(
        user_id,
        match_id
    )

    if not response["success"]:

        st.error(response["message"])

        return None

    record = response["record"]

    resume_analysis = None

    analysis_id = record.get("analysis_id")

    if analysis_id is not None:

        resume_response = fetch_analysis(
            user_id,
            analysis_id
        )

        if resume_response["success"]:

            resume_analysis = resume_response[
                "record"
            ]["analysis_json"]

    return prepare_job_interview_context(

        match_result=record["match_json"],

        resume_analysis=resume_analysis
    )


# Render interview configuration
def render_interview_configuration(
    user_id,
    scope
):

    with st.container(
        key="interview_configuration_panel"
    ):

        st.html("""
            <div class="rc-iv-section-label">
                INTERVIEW CONFIGURATION
            </div>

            <div class="rc-iv-section-title">
                Design your practice session.
            </div>

            <p class="rc-iv-section-description">
                Choose an interview format that matches
                your current preparation goals.
            </p>
        """)

        source = st.radio(

            "Interview context",

            options=CONTEXT_SOURCES,

            horizontal=True,

            key=f"{scope}_context_source"
        )

        try:

            if source == "Saved resume":

                context = render_resume_context(
                    user_id,
                    scope
                )

            elif source == "Saved job comparison":

                context = render_job_context(
                    user_id,
                    scope
                )

            else:

                context = render_manual_context(
                    scope
                )

        except (ValueError, KeyError, TypeError):

            st.error(
                "Unable to prepare the "
                "selected interview context."
            )

            return None

        if context is None:

            return None

        target_role = st.text_input(

            "Target role",

            value=context.get("target_role", ""),

            placeholder="e.g. Python Developer",

            max_chars=150,

            key=f"{scope}_target_role_{context['source']}"
        )

        left, right = st.columns(2)

        with left:

            interview_type = st.selectbox(

                "Interview type",

                options=INTERVIEW_TYPES,

                key=f"{scope}_interview_type"
            )

        with right:

            difficulty = st.selectbox(

                "Difficulty level",

                options=INTERVIEW_DIFFICULTIES,

                key=f"{scope}_difficulty"
            )

        question_count = st.radio(

            "Number of questions",

            options=QUESTION_COUNTS,

            horizontal=True,

            format_func=lambda value: (
                f"{value} questions"
            ),

            key=f"{scope}_question_count"
        )

        if len(target_role.strip()) < 2:

            st.info(
                "Enter your target role to continue."
            )

            return None

        try:

            return prepare_interview_payload(

                target_role=target_role,

                interview_type=interview_type,

                difficulty=difficulty,

                question_count=question_count,

                context=context
            )

        except ValueError as error:

            st.error(str(error))

            return None