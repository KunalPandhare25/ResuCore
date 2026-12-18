import time

import streamlit as st

from html import escape

from math import ceil

from services.interview_session_service import (
    MAX_ANSWER_LENGTH,
    create_interview_session,
    get_current_question,
    submit_interview_answer,
    skip_interview_question,
    abandon_interview,
    get_interview_statistics
)

from services.interview_evaluation_service import (
    prepare_evaluation_payload,
    evaluate_interview_answer
)

from services.ai_usage_service import (
    execute_managed_ai
)

from utils.ai_config import AIConfig

from components.interview_performance_ui import (
    render_interview_performance
)

from components.interview_history_ui import (
    render_save_interview
)


# Display readable interview text
def render_interview_text(value):

    st.html(
        '<div class="rc-interview-readable-text">'
        f'{escape(str(value))}'
        '</div>'
    )


# Display interview duration
def format_duration(seconds):

    minutes, seconds = divmod(seconds, 60)

    return f"{minutes}m {seconds}s"


# Display interview progress
def render_interview_progress(session):

    stats = get_interview_statistics(session)

    columns = st.columns(4)

    columns[0].metric(
        "Total questions",
        stats["total_questions"]
    )

    columns[1].metric(
        "Answered",
        stats["answered"]
    )

    columns[2].metric(
        "Skipped",
        stats["skipped"]
    )

    columns[3].metric(
        "Duration",
        format_duration(stats["duration_seconds"])
    )

    st.progress(stats["progress"] / 100)

    st.caption(
        f'{stats["progress"]:g}% completed'
    )


# Display the current question
def render_active_interview(session):

    render_interview_progress(session)

    question = get_current_question(session)

    if question is None:
        return

    scope = session["session_id"]

    number = question["question_number"]

    st.divider()

    st.caption(
        f'QUESTION {number} OF '
        f'{len(session["questions"])}'
    )

    st.caption(
        f'{question["category"].title()} · '
        f'{question["difficulty"]}'
    )

    st.subheader(question["question"])

    answer = st.text_area(

        "Your answer",

        placeholder=(
            "Explain your answer as if you were "
            "speaking to an interviewer..."
        ),

        height=220,

        max_chars=MAX_ANSWER_LENGTH,

        key=f"interview_answer_{scope}_{number}"
    )

    left, right = st.columns(2)

    with left:

        submitted = st.button(

            "Submit answer & continue",

            type="primary",

            use_container_width=True,

            key=f"submit_answer_{scope}_{number}"
        )

    with right:

        skipped = st.button(

            "Skip question",

            use_container_width=True,

            key=f"skip_answer_{scope}_{number}"
        )

    if submitted:

        try:

            submit_interview_answer(
                session,
                answer
            )

            st.rerun()

        except ValueError as error:

            st.warning(str(error))

    if skipped:

        skip_interview_question(session)

        st.rerun()

    st.divider()

    with st.expander("End interview early"):

        st.warning(
            "Your remaining questions will not be attempted."
        )

        if st.button(

            "Confirm end interview",

            key=f"end_interview_{scope}"
        ):

            abandon_interview(session)

            st.rerun()


# Display evaluation information
def render_evaluation_result(evaluation):

    left, right = st.columns(2)

    left.metric(

        "Answer score",

        f'{evaluation["overall_score"]:g}%'
    )

    right.metric(

        "Performance",

        evaluation["rating"]
    )

    st.write(evaluation["assessment"])

    st.markdown("#### Evaluation breakdown")

    for dimension, score in evaluation["scores"].items():

        st.write(
            f"{dimension.title()} — {score}/10"
        )

        st.progress(score / 10)

    sections = [

        ("Strengths", "strengths"),

        ("Areas for improvement", "improvements"),

        ("Missing topics", "missing_topics"),

        (
            "Learning recommendations",
            "learning_recommendations"
        )
    ]

    for title, field in sections:

        if evaluation[field]:

            st.markdown(f"#### {title}")

            for item in evaluation[field]:

                st.write(f"• {item}")

    st.markdown("#### Example improved answer")

    st.info(evaluation["improved_answer"])

    st.caption(
        "AI-generated feedback is intended for "
        "learning and interview practice."
    )


# Evaluate one submitted answer
def render_answer_evaluation(
    user_id,
    session,
    question,
    record
):

    if record["evaluation"] is not None:

        render_evaluation_result(
            record["evaluation"]
        )

        return

    scope = session["session_id"]

    number = question["question_number"]

    try:

        payload = prepare_evaluation_payload(

            session["configuration"],

            question,

            record["answer"]
        )

    except ValueError as error:

        st.error(str(error))

        return

    with st.expander(
        "Review information shared with Gemini"
    ):

        st.caption(
            "Review the information that will be "
            "submitted to Gemini for answer evaluation."
        )

        left, right = st.columns(2)

        with left:

            st.caption("Target role")
            st.text(payload["target_role"])

            st.caption("Question category")
            st.text(payload["category"].title())

        with right:

            st.caption("Difficulty level")
            st.text(payload["difficulty"])

        st.divider()

        st.markdown("**Interview question**")
        render_interview_text(payload["question"])

        st.markdown("**Your submitted answer**")
        render_interview_text(payload["candidate_answer"])

        st.divider()

        st.markdown("**Expected topics**")

        for topic in payload["expected_topics"]:

            st.text(f"• {topic}")

        st.markdown("**Evaluation criteria**")
        st.text(payload["evaluation_guidance"])

    consent = st.checkbox(

        "I agree to share this information with Gemini.",

        key=f"evaluation_consent_{scope}_{number}"
    )

    st.caption(
        "Avoid including confidential or sensitive "
        "personal information in interview answers."
    )

    if st.button(

        "Evaluate my answer",

        type="primary",

        disabled=not consent,

        key=f"evaluate_answer_{scope}_{number}"
    ):

        user = st.session_state.get("user")

        if not user or user["user_id"] != user_id:

            st.error("Authentication required.")

            return

        cooldown_key = f"ai_last_request_{user_id}"

        now = time.monotonic()

        last_request = st.session_state.get(
            cooldown_key, 0
        )

        if now - last_request < AIConfig.REQUEST_COOLDOWN:

            remaining = ceil(
                AIConfig.REQUEST_COOLDOWN - (now - last_request)
            )

            st.warning(
                f"Please wait {remaining} more second(s) "
                "before evaluating another answer."
            )

            return

        st.session_state[cooldown_key] = now

        with st.spinner("Evaluating your answer..."):

            response = execute_managed_ai(

                user_id,

                "interview_evaluation",

                lambda: evaluate_interview_answer(
                    payload,
                    consent=consent
                ),

                consent=consent
            )

        if response["success"]:

            record["evaluation"] = response["data"]

            st.rerun()

        else:

            st.error(
                response.get(
                    "message",
                    "Unable to evaluate answer."
                )
            )


# Display completed interview report
def render_completed_interview(
    user_id,
    session
):

    if session["status"] == "completed":

        st.success("Interview completed successfully.")

    else:

        st.info("Interview ended early.")

    render_interview_progress(session)

    st.divider()

    st.subheader("Review your answers")

    if not session["answers"]:

        st.info("No attempted questions to review.")

        return

    questions = {

        question["question_number"]: question

        for question in session["questions"]
    }

    for record in session["answers"]:

        number = record["question_number"]

        question = questions[number]

        status = record["status"].title()

        if record.get("evaluation") is not None:
            status = "Evaluated"

        label = f"Question {number} · {status}"

        with st.expander(label):

            st.markdown("#### Interview question")

            render_interview_text(question["question"])

            if record["status"] == "skipped":

                st.info("You skipped this question.")

                continue

            st.markdown("#### Your answer")

            render_interview_text(record["answer"])

            st.divider()

            render_answer_evaluation(

                user_id,

                session,

                question,

                record
            )


# Main interactive interview component
def render_interview_session(
    user_id,
    response,
    scope
):

    session_key = f"{scope}_practice_session"

    session = st.session_state.get(session_key)

    if session is None:

        configuration = response["configuration"]

        st.subheader("Your interview is ready")

        st.write(
            response["data"]["interview_overview"]
        )

        left, middle, right = st.columns(3)

        left.metric(
            "Questions",
            configuration["question_count"]
        )

        middle.metric(
            "Interview type",
            configuration["interview_type"]
        )

        right.metric(
            "Difficulty",
            configuration["difficulty"]
        )

        st.caption(
            "You will receive one question at a time."
        )

        if st.button(

            "Start interview",

            type="primary",

            key=f"{scope}_start_interview",

            use_container_width=True
        ):

            st.session_state[session_key] = (
                create_interview_session(response)
            )

            st.rerun()

        return

    if session["status"] == "active":

        render_active_interview(session)

    else:

        render_completed_interview(
            user_id,
            session
        )

        render_interview_performance(
            user_id,
            session
        )

        render_save_interview(
            user_id,
            session
        )

        if st.button(

            "Practice again",

            key=f"{scope}_restart_interview"
        ):

            st.session_state[session_key] = (
                create_interview_session(response)
            )

            st.rerun()