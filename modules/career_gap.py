
import hashlib
import json
import time

from html import escape

import streamlit as st

from components.navigation import navigate_to

from components.career_gap_results_ui import (
    render_career_gap_results,
    render_learning_roadmap
)

from services.match_history_service import (
    fetch_match_history,
    fetch_match
)

from services.career_gap_service import (
    analyze_career_gaps
)

from services.learning_roadmap_service import (
    ROADMAP_DURATIONS,
    LEARNING_APPROACHES,
    prepare_roadmap_payload,
    generate_learning_roadmap
)

from services.ai_usage_service import (
    execute_managed_ai
)

from utils.ai_config import (
    AIConfig,
    validate_ai_config
)

from components.career_history_ui import (
    render_save_career_report
)


# Render workspace heading
def render_career_gap_header():

    st.caption(
        "WORKSPACE / CAREER GAP ANALYZER"
    )

    st.html("""
        <div class="rc-cg-hero">

            <div class="rc-cg-eyebrow">
                03 / DEVELOPMENT INTELLIGENCE
            </div>

            <div class="rc-cg-title">
                Bridge the gap. Build your future.
            </div>

            <div class="rc-cg-description">
                Understand what stands between
                your current profile and your
                next career opportunity.
            </div>

        </div>
    """)


# Render empty opportunity state
def render_no_saved_opportunities():

    st.info(
        "Save a job comparison before "
        "creating a career development analysis."
    )

    st.button(
        "Open Job Matcher",
        key="career_gap_open_matcher",
        type="primary",
        on_click=navigate_to,
        args=("job_matcher",)
    )


# Select owned saved job comparison
def select_career_opportunity(user_id):

    response = fetch_match_history(
        user_id
    )

    if not response["success"]:

        st.error(response["message"])

        return None

    records = response["records"]

    if not records:

        render_no_saved_opportunities()

        return None

    options = {
        record["match_id"]: (
            f'{record["job_title"]} · '
            f'{record["company"]} · '
            f'#{record["match_id"]}'
        )
        for record in records
    }

    match_id = st.selectbox(
        "Select your target opportunity",
        options=list(options),
        format_func=lambda value: options[value],
        key=f"career_gap_job_{user_id}"
    )

    response = fetch_match(
        user_id,
        match_id
    )

    if not response["success"]:

        st.error(response["message"])

        return None

    return response["record"]


# Display approved AI request information
def render_roadmap_preview(payload):

    with st.expander(
        "Review information shared with Gemini"
    ):

        st.caption(
            "Review your learning preferences "
            "and professional information "
            "before approving generation."
        )

        for field, value in payload.items():

            label = field.replace(
                "_", " "
            ).title()

            if isinstance(value, list):

                display = ", ".join(
                    str(item)
                    for item in value
                )

            else:

                display = str(value)

            st.html(f"""
                <div class="rc-cg-preview">

                    <div class="rc-cg-label">
                        {escape(label)}
                    </div>

                    <div class="rc-cg-preview-value">
                        {escape(display or "Not provided")}
                    </div>

                </div>
            """)

    st.caption(
        "The approved information and internal "
        "learning instructions will be processed "
        "externally by Google Gemini."
    )


# Generate and display managed AI roadmap
def render_roadmap_generation(
    user_id,
    payload,
    scope
):

    fingerprint = hashlib.sha256(
        json.dumps(
            payload,
            sort_keys=True,
            ensure_ascii=False
        ).encode("utf-8")
    ).hexdigest()

    request_scope = (
        f"{scope}_{fingerprint[:16]}"
    )

    result_key = f"{scope}_roadmap_result"

    render_roadmap_preview(payload)

    consent = st.checkbox(
        "I approve sharing this information "
        "with Google Gemini.",
        key=f"{request_scope}_consent"
    )

    if st.button(
        "Generate personalized roadmap",
        key=f"{request_scope}_generate",
        type="primary",
        disabled=not consent,
        use_container_width=True
    ):

        user = st.session_state.get("user")

        if (
            not user
            or user["user_id"] != user_id
        ):

            st.error("Authentication required.")

            return

        cooldown_key = (
            f"ai_last_request_{user_id}"
        )

        current_time = time.monotonic()

        last_request = st.session_state.get(
            cooldown_key
        )

        if (
            last_request is not None
            and current_time - last_request
            < AIConfig.REQUEST_COOLDOWN
        ):

            st.warning(
                "Please allow a short interval "
                "between AI requests."
            )

        else:

            st.session_state[cooldown_key] = (
                current_time
            )

            st.session_state.pop(
                result_key,
                None
            )

            with st.spinner(
                "Creating your personalized "
                "learning roadmap..."
            ):

                response = execute_managed_ai(
                    user_id=user_id,
                    task="learning_roadmap",
                    consent=consent,
                    generator=lambda: (
                        generate_learning_roadmap(
                            payload,
                            consent=consent
                        )
                    )
                )

            if response["success"]:

                st.session_state[result_key] = {
                    "user_id": user_id,
                    "fingerprint": fingerprint,
                    "response": response
                }

                st.success(response["message"])

            else:

                st.error(response["message"])

    stored = st.session_state.get(
        result_key
    )

    if not stored:
        return

    if (
        stored["user_id"] != user_id
        or stored["fingerprint"] != fingerprint
    ):

        st.info(
            "Your learning preferences have changed. "
            "Generate a new roadmap to continue."
        )

        return

    response = stored["response"]

    if response.get("usage_warning"):

        st.warning(
            response["usage_warning"]
        )

    st.divider()

    render_learning_roadmap(
        response,
        request_scope
    )

    render_save_career_report(
        report_type="learning_roadmap",
        result=response,
        scope=(
            f'{request_scope}_'
            f'{response.get("request_id") or "untracked"}'
            '_roadmap'
        ),
        default_title=(
            "Learning Roadmap — "
            + response["preferences"]["target_role"]
        )
    )

    if st.button(
        "Clear learning roadmap",
        key=f"{request_scope}_clear"
    ):

        st.session_state.pop(
            result_key,
            None
        )

        st.rerun()


# Render learning preferences
def render_learning_preferences(
    user_id,
    result,
    scope
):

    st.divider()

    st.subheader(
        "Build your learning roadmap"
    )

    st.caption(
        "Choose the skills you genuinely "
        "need to develop. An undetected resume "
        "skill may already be familiar to you."
    )

    configuration = validate_ai_config()

    if not configuration["success"]:

        st.info(
            configuration["message"]
        )

        return

    available_skills = result["missing_skills"]

    if not available_skills:

        st.info(
            "No recognized skill gaps are "
            "available for a gap-based roadmap."
        )

        return

    with st.container(
        key="career_gap_preferences"
    ):

        selected = st.multiselect(
            "Skills you want to develop",
            options=available_skills,
            max_selections=10,
            key=f"{scope}_skills"
        )

        left, right = st.columns(2)

        with left:

            weeks = st.selectbox(
                "Learning duration",
                options=ROADMAP_DURATIONS,
                index=1,
                format_func=lambda value: (
                    f"{value} weeks"
                ),
                key=f"{scope}_weeks"
            )

        with right:

            weekly_hours = st.number_input(
                "Study hours per week",
                min_value=2,
                max_value=30,
                value=7,
                step=1,
                key=f"{scope}_hours"
            )

        approach = st.radio(
            "Preferred learning approach",
            options=LEARNING_APPROACHES,
            key=f"{scope}_approach"
        )

        st.metric(
            "Available learning time",
            f"{weeks * weekly_hours} hours"
        )

        if not selected:

            st.info(
                "Select at least one skill "
                "to create your roadmap."
            )

            return

        try:

            payload = prepare_roadmap_payload(
                gap_result=result,
                selected_skills=selected,
                weeks=weeks,
                weekly_hours=weekly_hours,
                approach=approach
            )

        except ValueError as error:

            st.warning(str(error))

            return

        render_roadmap_generation(
            user_id,
            payload,
            scope
        )


# Main Career Gap Analyzer
def render_career_gap():

    user = st.session_state.get("user")

    if not user:
        st.stop()

    user_id = user["user_id"]

    st.button(
        "← Back to overview",
        key="career_gap_back",
        on_click=navigate_to,
        args=("dashboard",)
    )

    render_career_gap_header()

    record = select_career_opportunity(
        user_id
    )

    if record is None:
        return

    result = analyze_career_gaps(
        record["match_json"]
    )

    if not result["success"]:

        st.error(result["message"])

        return

    scope = (
        f'career_gap_{user_id}_'
        f'{record["match_id"]}'
    )

    st.caption(
        f'Associated resume: {record["file_name"]}'
    )

    render_career_gap_results(
        result,
        scope
    )

    gap_fingerprint = hashlib.sha256(
        json.dumps(
            result,
            sort_keys=True,
            ensure_ascii=False
        ).encode("utf-8")
    ).hexdigest()[:16]

    render_save_career_report(
        report_type="career_gap",
        result=result,
        scope=f"{scope}_{gap_fingerprint}_gap",
        default_title=(
            f'Career Gap — {result["job_title"]}'
        )
    )

    render_learning_preferences(
        user_id,
        result,
        scope
    )