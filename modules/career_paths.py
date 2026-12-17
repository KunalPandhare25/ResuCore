import hashlib
import json
import time

from html import escape

import streamlit as st

from components.navigation import navigate_to

from components.career_path_results_ui import (
    render_career_predictions,
    render_ai_career_results
)

from services.resume_history_service import (
    fetch_history,
    fetch_analysis
)

from services.career_path_service import (
    CAREER_INTERESTS,
    WORK_PREFERENCES,
    prepare_career_profile,
    predict_career_paths
)

from services.ai_career_service import (
    prepare_career_payload,
    generate_career_recommendations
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

# Render workspace header
def render_career_paths_header():

    st.caption("WORKSPACE / CAREER PATHS")

    st.html("""
        <div class="rc-cp-hero">

            <div class="rc-cp-hero-eyebrow">
                06 / CAREER EXPLORATION
            </div>

            <div class="rc-cp-hero-title">
                Your potential has many directions.
            </div>

            <div class="rc-cp-hero-description">
                Explore career paths that align with
                your skills, interests and preferred
                way of working.
            </div>

        </div>
    """)


# Select an owned saved resume
def select_career_resume(user_id):

    response = fetch_history(user_id)

    if not response["success"]:

        st.error(response["message"])

        return None

    records = response["records"]

    if not records:

        st.info(
            "Analyze and save your resume before "
            "exploring career recommendations."
        )

        st.button(
            "Open Resume Analyzer",
            key="career_paths_open_analyzer",
            type="primary",
            on_click=navigate_to,
            args=("resume_analyzer",)
        )

        return None

    options = {
        record["analysis_id"]: (
            record["file_name"]
            + f' · #{record["analysis_id"]}'
        )
        for record in records
    }

    analysis_id = st.selectbox(
        "Select your professional profile",
        options=list(options),
        format_func=lambda value: options[value],
        key=f"career_path_resume_{user_id}"
    )

    response = fetch_analysis(
        user_id,
        analysis_id
    )

    if not response["success"]:

        st.error(response["message"])

        return None

    return response["record"]


# Format candidate information without exposing raw Python lists
def career_preview_label(field):

    return escape(str(field).replace("_", " ").title())


# Render nested values safely
def build_career_preview_value(value, field=""):

    if value is None:
        return '<span class="rc-ap-muted">Not available (null)</span>'

    if isinstance(value, dict):

        if not value:
            return '<span class="rc-ap-muted">No information ({})</span>'

        rows = "".join(
            f'<div class="rc-ap-field">'
            f'<div class="rc-ap-field-label">{career_preview_label(name)}</div>'
            f'{build_career_preview_value(detail, str(name))}'
            f'</div>'
            for name, detail in value.items()
        )

        return f'<div class="rc-ap-record">{rows}</div>'

    if isinstance(value, list):

        if not value:
            return '<span class="rc-ap-muted">Not detected (empty list)</span>'

        # Short skill and section names use wrapping chips.
        chip_field = any(
            word in field.lower()
            for word in ("skill", "technolog", "section", "interest", "preference")
        )

        if chip_field and all(
            isinstance(item, str) and len(item) <= 100
            for item in value
        ):

            chips = "".join(
                f'<span class="rc-ap-chip">{escape(item) if item else "(empty string)"}</span>'
                for item in value
            )

            return f'<div class="rc-ap-chips">{chips}</div>'

        if all(isinstance(item, (str, int, float, bool)) for item in value):

            rows = "".join(
                f'<li>{build_career_preview_value(item)}</li>'
                for item in value
            )

            return f'<ul class="rc-ap-list">{rows}</ul>'

        records = "".join(
            f'<div class="rc-ap-entry">{build_career_preview_value(item)}</div>'
            for item in value
        )

        return f'<div class="rc-ap-records">{records}</div>'

    if isinstance(value, bool):
        value = "true" if value else "false"

    if value == "":
        return '<span class="rc-ap-muted">Not provided (empty string)</span>'

    return f'<div class="rc-ap-value">{escape(str(value))}</div>'


# Render candidate information preview
def render_career_preview(payload):

    with st.expander(
        "Review information shared with Gemini"
    ):

        st.caption(
            "Review your professional information "
            "and career preferences before approving."
        )

        overview = []
        details = []

        for field, value in payload.items():

            if field == "ranked_career_roles":
                continue

            card = (
                f'<div class="rc-ap-card">'
                f'<div class="rc-ap-label">{career_preview_label(field)}</div>'
                f'{build_career_preview_value(value, str(field))}'
                f'</div>'
            )

            if (
                isinstance(value, (int, float, bool))
                or (
                    isinstance(value, str)
                    and len(value) <= 100
                )
            ):
                overview.append(card)
            else:
                details.append(card)

        if "ranked_career_roles" in payload:

            roles = payload["ranked_career_roles"]

            if isinstance(roles, list) and roles:

                role_cards = []

                for role in roles:

                    if isinstance(role, dict) and "title" in role:

                        title = build_career_preview_value(role["title"])

                        fields = {
                            field: value
                            for field, value in role.items()
                            if field != "title"
                        }

                        body = (
                            build_career_preview_value(fields)
                            if fields else ""
                        )

                        role_cards.append(
                            '<div class="rc-ap-entry">'
                            '<div class="rc-ap-field">'
                            '<div class="rc-ap-field-label">Title</div>'
                            + title + '</div>' + body + '</div>'
                        )

                    else:

                        role_cards.append(
                            '<div class="rc-ap-entry">'
                            + build_career_preview_value(role)
                            + '</div>'
                        )

                role_content = (
                    '<div class="rc-ap-records">'
                    + "".join(role_cards) + '</div>'
                )

            else:

                role_content = build_career_preview_value(roles)

            details.append(
                '<div class="rc-ap-card">'
                '<div class="rc-ap-label">Career profiles shared</div>'
                + role_content + '</div>'
            )

        st.html(
            '<div class="rc-ap-preview">'
            '<div class="rc-ap-overview">' + "".join(overview) + '</div>'
            '<div class="rc-ap-details">' + "".join(details) + '</div>'
            '</div>'
        )

    st.caption(
        "The displayed professional information "
        "and internal career guidance instructions "
        "will be processed externally by Google Gemini."
    )


# Generate personalized AI guidance
def render_career_ai_generation(
    user_id,
    prediction,
    scope
):

    st.divider()

    st.subheader("Personalized career guidance")

    configuration = validate_ai_config()

    if not configuration["success"]:

        st.info(configuration["message"])

        return

    try:

        payload = prepare_career_payload(
            prediction
        )

    except ValueError as error:

        st.warning(str(error))

        return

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

    result_key = f"{scope}_ai_career_result"

    render_career_preview(payload)

    consent = st.checkbox(
        "I approve sharing this information "
        "with Google Gemini.",
        key=f"{request_scope}_consent"
    )

    if st.button(
        "Generate personalized career guidance ↗",
        key=f"{request_scope}_generate",
        type="primary",
        disabled=not consent,
        use_container_width=True
    ):

        user = st.session_state.get("user")

        if not user or user["user_id"] != user_id:

            st.error("Authentication required.")

            return

        cooldown_key = (
            f"ai_last_request_{user_id}"
        )

        current_time = time.monotonic()

        previous = st.session_state.get(
            cooldown_key
        )

        if (
            previous is not None
            and current_time - previous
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
                "Exploring your career possibilities..."
            ):

                response = execute_managed_ai(
                    user_id=user_id,
                    task="career_recommendations",
                    consent=consent,
                    generator=lambda: (
                        generate_career_recommendations(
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

    stored = st.session_state.get(result_key)

    if not stored:
        return

    if (
        stored["user_id"] != user_id
        or stored["fingerprint"] != fingerprint
    ):

        st.info(
            "Your career preferences have changed. "
            "Generate updated guidance."
        )

        return

    response = stored["response"]

    if response.get("usage_warning"):

        st.warning(response["usage_warning"])

    render_ai_career_results(
        response,
        prediction,
        request_scope
    )

    render_save_career_report(
        report_type="career_recommendations",
        result=response,
        scope=(
            f'{request_scope}_'
            f'{response.get("request_id") or "untracked"}'
            '_recommendations'
        ),
        default_title="Personalized Career Recommendations"
    )

    if st.button(
        "Clear career guidance",
        key=f"{request_scope}_clear"
    ):

        st.session_state.pop(result_key, None)

        st.rerun()

# Render career preferences
def render_career_preferences(
    user_id,
    record,
    scope
):

    analysis = record["analysis_json"]

    with st.container(
        key="career_preferences_panel"
    ):

        st.subheader("Discover what drives you")

        st.caption(
            "Select interests and working activities "
            "that genuinely appeal to you."
        )

        with st.form(f"{scope}_preferences_form"):

            interests = st.multiselect(
                "What are you interested in?",
                options=CAREER_INTERESTS,
                max_selections=6
            )

            preferences = st.multiselect(
                "How do you prefer to work?",
                options=WORK_PREFERENCES,
                max_selections=5
            )

            limit = st.selectbox(
                "Number of career recommendations",
                options=[3, 5, 8],
                index=1
            )

            submitted = st.form_submit_button(
                "Explore my career paths ↗",
                type="primary",
                use_container_width=True
            )

        if submitted:

            st.session_state.pop(
                f"{scope}_prediction",
                None
            )

            st.session_state.pop(
                f"{scope}_ai_career_result",
                None
            )

            if not interests or not preferences:

                st.warning(
                    "Select at least one career "
                    "interest and one work preference."
                )

                return

            try:

                profile = prepare_career_profile(
                    analysis,
                    interests,
                    preferences
                )

                result = predict_career_paths(
                    profile,
                    limit=limit
                )

            except (ValueError, OSError, KeyError):

                st.error(
                    "Unable to complete career analysis."
                )

                return

            if result["success"]:

                st.session_state[
                    f"{scope}_prediction"
                ] = result

                st.success(
                    "Career alignment analysis completed."
                )

            else:

                st.error(result["message"])

    prediction = st.session_state.get(
        f"{scope}_prediction"
    )

    if not prediction:
        return

    st.divider()

    render_career_predictions(
        prediction,
        scope
    )

    prediction_hash = hashlib.sha256(
        json.dumps(
            prediction,
            sort_keys=True,
            ensure_ascii=False
        ).encode("utf-8")
    ).hexdigest()[:16]

    render_save_career_report(

        report_type="career_paths",

        result=prediction,

        scope=(
            f"{scope}_{prediction_hash}_paths"
        ),

        default_title="Career Path Exploration"
    )

    render_career_ai_generation(
        user_id,
        prediction,
        scope
    )

# Main career exploration workspace
def render_career_paths():

    user = st.session_state.get("user")

    if not user:
        st.stop()

    user_id = user["user_id"]

    st.button(
        "← Back to overview",
        key="career_paths_back",
        on_click=navigate_to,
        args=("dashboard",)
    )

    render_career_paths_header()

    record = select_career_resume(user_id)

    if record is None:
        return

    scope = (
        f'career_paths_{user_id}_'
        f'{record["analysis_id"]}'
    )

    render_career_preferences(
        user_id,
        record,
        scope
    )