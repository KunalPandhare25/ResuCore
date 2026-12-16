import hashlib
import json
import time

import streamlit as st

from components.navigation import (
    navigate_to
)

from components.interview_setup_ui import (
    render_interview_header,
    render_interview_workflow,
    render_interview_configuration
)

from services.ai_interview_service import (
    generate_interview_questions
)

from services.ai_usage_service import (
    execute_managed_ai
)

from utils.ai_config import (
    AIConfig,
    validate_ai_config
)

from components.interview_session_ui import (
    render_interview_session
)

def render_interview_preview(payload):

    configuration = payload["interview_configuration"]
    context = payload["candidate_context"]
    categories = payload["allowed_question_categories"]

    def render_context(data):

        for key, value in data.items():

            label = key.replace("_", " ").capitalize()

            if value is None or value == "" or value == []:
                continue

            if isinstance(value, dict):

                st.markdown(f"**{label}**")
                render_context(value)

            elif isinstance(value, list):

                st.markdown(f"**{label}**")

                for item in value:

                    if isinstance(item, dict):
                        render_context(item)
                    else:
                        st.text(f"• {item}")

            else:

                st.caption(label)
                st.text(str(value))

    with st.expander("Review information shared with Gemini"):

        with st.container(key="interview_privacy_preview"):

            st.caption(
                "Review the information before sending "
                "it to Gemini for question generation."
            )

            st.markdown("#### Interview configuration")

            left, right = st.columns(2)

            with left:

                st.caption("Target role")
                st.text(configuration["target_role"])

                st.caption("Interview type")
                st.text(configuration["interview_type"])

            with right:

                st.caption("Difficulty level")
                st.text(configuration["difficulty"])

                st.caption("Number of questions")
                st.text(str(configuration["question_count"]))

            st.divider()

            st.markdown("#### Question categories")

            st.text(
                ", ".join(
                    category.title()
                    for category in categories
                )
            )

            st.divider()

            st.markdown("#### Candidate information")

            render_context(context)
            

# Generate interview question set
def render_interview_generation(
    user_id,
    payload,
    scope
):

    configuration = validate_ai_config()

    if not configuration["success"]:

        st.info(configuration["message"])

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

    result_key = f"{scope}_generated_interview"

    render_interview_preview(
        payload
    )

    consent = st.checkbox(

        "I approve sharing this interview "
        "information with Google Gemini.",

        key=f"{request_scope}_consent"
    )

    if st.button(

        "Generate interview questions ↗",

        key=f"{request_scope}_generate",

        disabled=not consent,

        type="primary",

        use_container_width=True
    ):

        user = st.session_state.get("user")

        if (
            not user
            or user["user_id"] != user_id
        ):

            st.error(
                "Authentication required."
            )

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
                "Preparing your personalized interview..."
            ):

                response = execute_managed_ai(

                    user_id=user_id,

                    task="interview_questions",

                    consent=consent,

                    generator=lambda: (
                        generate_interview_questions(
                            payload,
                            consent=consent
                        )
                    )
                )

            if response["success"]:

                st.session_state.pop(
                    f"{request_scope}_practice_session",
                    None
                )

                st.session_state[result_key] = {

                    "user_id": user_id,

                    "fingerprint": fingerprint,

                    "response": response
                }

                st.success(
                    response["message"]
                )

            else:

                st.error(
                    response["message"]
                )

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
            "Your interview configuration has changed. "
            "Generate an updated question set."
        )

        return

    response = stored["response"]

    if response.get("usage_warning"):

        st.warning(
            response["usage_warning"]
        )

    st.divider()

    render_interview_session(
        user_id,
        response,
        request_scope
    )

    if st.button(

        "Clear interview questions",

        key=f"{request_scope}_clear",

        use_container_width=True
    ):

        st.session_state.pop(
            result_key,
            None
        )

        st.session_state.pop(
            f"{request_scope}_practice_session",
            None
        )

        st.rerun()


# Main Mock Interview workspace
def render_mock_interview():

    user = st.session_state.get("user")

    if not user:

        st.stop()

    user_id = user["user_id"]

    scope = f"mock_interview_{user_id}"

    st.button(

        "← Back to overview",

        key="mock_interview_back",

        on_click=navigate_to,

        args=("dashboard",)
    )

    st.caption(
        "WORKSPACE / MOCK INTERVIEW"
    )

    render_interview_header()

    render_interview_workflow()

    payload = render_interview_configuration(
        user_id,
        scope
    )

    if payload is None:

        return

    render_interview_generation(

        user_id=user_id,

        payload=payload,

        scope=scope
    )