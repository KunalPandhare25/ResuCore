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

from services.job_readiness_service import (
    READINESS_QUESTIONS,
    analyze_job_readiness
)

from components.career_history_ui import (
    render_save_career_report
)

# Render job readiness questionnaire
def render_readiness_questionnaire(
    user_id,
    gap_result,
    scope
):

    with st.container(
        key="job_readiness_panel"
    ):

        st.subheader(
            "Evaluate your job preparation"
        )

        st.caption(
            "Select the level that best represents "
            "your actual preparation and evidence."
        )

        with st.form(
            f"{scope}_assessment_form"
        ):

            ratings = {}

            for key, question in READINESS_QUESTIONS.items():

                ratings[key] = render_assessment_question(
                    label=key.replace(
                        "_", " "
                    ).title(),
                    question=question,
                    key=f"{scope}_{key}"
                )

            submitted = st.form_submit_button(
                "Evaluate my job readiness ↗",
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

            result = analyze_job_readiness(
                gap_result=gap_result,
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
                    "Job readiness assessment completed."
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
        report_type="job_readiness",
        result=result,
        scope=(
            f"{scope}_{assessment_hash}_"
            f'{st.session_state.get(f"{scope}_assessment_revision", 0)}'
            "_save"
        ),
        default_title=(
            f'Job Readiness — {result["job_title"]}'
        )
    )

    render_assessment_ai(
        user_id,
        result,
        scope
    )


# Main Job Readiness workspace
def render_job_readiness():

    user = st.session_state.get("user")

    if not user:
        st.stop()

    user_id = user["user_id"]

    st.button(
        "← Back to overview",
        key="job_readiness_back",
        on_click=navigate_to,
        args=("dashboard",)
    )

    st.caption(
        "WORKSPACE / JOB READINESS"
    )

    render_assessment_header(
        "08 / OPPORTUNITY INTELLIGENCE",
        "Be prepared for what's next.",
        (
            "Evaluate your technical foundation, "
            "practical evidence and interview "
            "preparation for your target opportunity."
        )
    )

    selected = select_assessment_opportunity(
        user_id,
        f"job_readiness_{user_id}"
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
        f'job_readiness_{user_id}_'
        f'{record["match_id"]}_{fingerprint}'
    )

    render_readiness_questionnaire(
        user_id,
        gap_result,
        scope
    )