import hashlib
import json
import time

import streamlit as st

from components.navigation import navigate_to

from components.career_assessment_ui import (
    render_assessment_header,
    select_assessment_opportunity,
    render_assessment_question,
    render_local_assessment,
    render_assessment_ai
)

from services.reality_check_service import (
    CAREER_GOALS,
    TARGET_TIMELINES,
    analyze_reality_check
)

from components.career_history_ui import (
    render_save_career_report
)

REALITY_QUESTIONS = {
    "technical_understanding": (
        "How well do you understand the fundamental "
        "technical concepts for your target career?"
    ),
    "project_preparation": (
        "How much relevant practical project "
        "experience have you developed?"
    ),
    "interview_preparation": (
        "How confidently can you explain your skills "
        "and projects during an interview?"
    ),
    "learning_consistency": (
        "How consistently do you follow your "
        "personal learning and development goals?"
    )
}


# Render career expectation questionnaire
def render_reality_questionnaire(
    user_id,
    gap_result,
    scope
):

    with st.container(
        key="reality_assessment_panel"
    ):

        st.subheader(
            "Define your career expectations"
        )

        st.caption(
            "Answer honestly according to your "
            "current preparation rather than "
            "your desired future abilities."
        )

        with st.form(
            f"{scope}_assessment_form"
        ):

            goal = st.selectbox(
                "Your career goal",
                options=CAREER_GOALS
            )

            left, right = st.columns(2)

            with left:

                target_weeks = st.selectbox(
                    "Target timeline",
                    options=TARGET_TIMELINES,
                    index=2,
                    format_func=lambda value: (
                        f"{value} weeks"
                    )
                )

            with right:

                weekly_hours = st.number_input(
                    "Study hours per week",
                    min_value=1,
                    max_value=40,
                    value=10,
                    step=1
                )

            st.markdown(
                "### Assess your current foundation"
            )

            ratings = {}

            for key, question in REALITY_QUESTIONS.items():

                ratings[key] = render_assessment_question(
                    label=key.replace(
                        "_", " "
                    ).title(),
                    question=question,
                    key=f"{scope}_{key}"
                )

            submitted = st.form_submit_button(
                "Evaluate my career preparation ↗",
                type="primary",
                use_container_width=True
            )

        if submitted:

            st.session_state.pop(
                f"{scope}_assessment",
                None
            )

            st.session_state.pop(
                f"{scope}_ai_assessment",
                None
            )

            result = analyze_reality_check(
                gap_result=gap_result,
                goal=goal,
                target_weeks=target_weeks,
                weekly_hours=weekly_hours,
                ratings=ratings
            )

            if result["success"]:

                st.session_state[
                    f"{scope}_assessment"
                ] = result

                st.session_state[
                    f"{scope}_assessment_revision"
                ] = time.monotonic_ns()

                st.success(
                    "Career preparation assessment completed."
                )

            else:

                st.error(result["message"])

    result = st.session_state.get(
        f"{scope}_assessment"
    )

    if not result:
        return

    st.divider()

    render_local_assessment(
        result,
        scope
    )

    assessment_hash = hashlib.sha256(
        json.dumps(
            result,
            sort_keys=True,
            ensure_ascii=False
        ).encode("utf-8")
    ).hexdigest()[:16]

    render_save_career_report(
        report_type="reality_check",
        result=result,
        scope=(
            f"{scope}_{assessment_hash}_"
            f'{st.session_state.get(f"{scope}_assessment_revision", 0)}'
            "_save"
        ),
        default_title=(
            f'Reality Check — {result["job_title"]}'
        )
    )

    render_assessment_ai(
        user_id,
        result,
        scope
    )

# Main Reality Check workspace
def render_reality_check():

    user = st.session_state.get("user")

    if not user:
        st.stop()

    user_id = user["user_id"]

    st.button(
        "← Back to overview",
        key="reality_check_back",
        on_click=navigate_to,
        args=("dashboard",)
    )

    st.caption(
        "WORKSPACE / REALITY CHECK"
    )

    render_assessment_header(
        "07 / CAREER REALITY INTELLIGENCE",
        "Ambition meets preparation.",
        (
            "Understand your current foundation, "
            "evaluate your career expectations "
            "and build a practical path forward."
        )
    )

    selected = select_assessment_opportunity(
        user_id,
        f"reality_check_{user_id}"
    )

    if selected is None:
        return

    record = selected["record"]

    gap_result = selected["gap_result"]

    fingerprint = hashlib.sha256(
        json.dumps(
            gap_result,
            sort_keys=True,
            ensure_ascii=False
        ).encode("utf-8")
    ).hexdigest()[:12]

    scope = (
        f'reality_check_{user_id}_'
        f'{record["match_id"]}_{fingerprint}'
    )

    render_reality_questionnaire(
        user_id,
        gap_result,
        scope
    )