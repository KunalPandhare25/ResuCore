
import hashlib
import json
import time

from html import escape

import streamlit as st

from utils.ai_config import (
    validate_ai_config
)

from services.ai_usage_service import (
    execute_managed_ai
)

from services.ai_resume_service import (
    prepare_resume_context,
    build_feedback_prompt,
    build_summary_prompt,
    generate_resume_intelligence,
    sanitize_professional_text,
)

from components.ai_history_ui import (
    render_save_ai_result
)


REQUEST_COOLDOWN = 10


# Render AI intelligence heading
def render_ai_resume_header():

    st.html("""
        <div class="rc-ai-hero">

            <div class="rc-ai-eyebrow">
                ✦ GENERATIVE AI / RESUME INTELLIGENCE
            </div>

            <div class="rc-ai-title">
                Discover your potential.
            </div>

            <div class="rc-ai-description">
                Turn your resume insights into
                meaningful career improvements.
            </div>

        </div>
    """)


# Render AI status
def render_ai_status():

    configuration = validate_ai_config()

    if not configuration["success"]:

        st.info(
            configuration["message"]
        )

        return False

    st.caption(
        "AI provider: Google Gemini · "
        f'{configuration["model"]}'
    )

    return True


# Generate scoped identifier
def create_request_scope(
    user_id,
    analysis
):

    context = prepare_resume_context(
        analysis
    )

    payload = json.dumps(
        context,
        sort_keys=True,
        ensure_ascii=False
    )

    fingerprint = hashlib.sha256(
        payload.encode("utf-8")
    ).hexdigest()[:16]

    return f"ai_resume_{user_id}_{fingerprint}"


# Render plain text list
def render_ai_items(items):

    if not items:

        st.caption(
            "No additional items identified."
        )

        return

    for item in items:

        st.html(f"""
            <div class="rc-ai-list-item">
                <span class="rc-ai-list-dot"></span>
                <span>{escape(item)}</span>
            </div>
        """)


# Render AI provider metadata
def render_ai_metadata(response):

    usage = response.get("usage", {})

    st.caption(
        f'Model: {response["model"]} · '
        f'Total tokens: '
        f'{usage.get("total_tokens") or "N/A"}'
    )

    st.caption(
        response.get("disclaimer", "")
    )


# Render AI feedback
def render_feedback_results(
    response,
    scope
):

    data = response["data"]

    assessment = escape(
        data["overall_assessment"]
    )

    st.html(f"""
        <div class="rc-ai-assessment">

            <div class="rc-ai-section-label">
                AI OVERALL ASSESSMENT
            </div>

            <p>{assessment}</p>

        </div>
    """)

    st.subheader("Professional strengths")

    render_ai_items(
        data["strengths"]
    )

    st.subheader("Improvement opportunities")

    if not data["improvements"]:

        st.caption(
            "No additional improvements identified."
        )

    for item in data["improvements"]:

        priority = item["priority"]

        st.html(f"""
            <div class="rc-ai-improvement">

                <div class="rc-ai-priority
                            rc-ai-priority-{priority}">

                    {escape(priority.title())}
                    priority

                </div>

                <strong>
                    {escape(item["area"])}
                </strong>

                <p>
                    {escape(item["issue"])}
                </p>

                <div class="rc-ai-recommendation">

                    {escape(item["recommendation"])}

                </div>

            </div>
        """)

    st.subheader("ATS recommendations")

    render_ai_items(
        data["ats_recommendations"]
    )

    st.subheader("Your action plan")

    render_ai_items(
        data["action_plan"]
    )

    render_ai_metadata(response)

    st.download_button(
        "Download AI feedback report",
        data=json.dumps(
            response,
            indent=4,
            ensure_ascii=False
        ),
        file_name="resucore_ai_feedback.json",
        mime="application/json",
        key=f"{scope}_feedback_download",
        use_container_width=True
    )


# Render generated professional summary
def render_summary_results(
    response,
    scope
):

    data = response["data"]

    st.html(f"""
        <div class="rc-ai-summary">

            <div class="rc-ai-section-label">
                GENERATED PROFESSIONAL HEADLINE
            </div>

            <div class="rc-ai-headline">
                {escape(data["headline"])}
            </div>

            <div class="rc-ai-section-label">
                PROFESSIONAL SUMMARY
            </div>

            <p>
                {escape(data["summary"])}
            </p>

            <div class="rc-ai-word-count">
                {len(data["summary"].split())} words
            </div>

        </div>
    """)

    st.subheader("Key highlights")

    render_ai_items(
        data["key_highlights"]
    )

    if data["review_notes"]:

        st.subheader("Before using this summary")

        render_ai_items(
            data["review_notes"]
        )

    render_ai_metadata(response)

    st.download_button(
        "Download professional summary",
        data=(
            data["headline"]
            + "\n\n"
            + data["summary"]
        ),
        file_name="resucore_professional_summary.txt",
        mime="text/plain",
        key=f"{scope}_summary_download",
        use_container_width=True
    )


# Render generation controls
def render_ai_generation(
    prompt,
    task,
    scope,          
    user_id
):

    request_hash = hashlib.sha256(
        prompt.encode("utf-8")
    ).hexdigest()[:16]

    request_scope = (
        f"{scope}_{task}_{request_hash}"
    )

    result_key = (
        f"{scope}_{task}_result"
    )

    consent_key = (
        f"{request_scope}_consent"
    )

    # Preview information shared with Gemini
    with st.container(key=f"ai_preview_{request_scope}"):

        with st.expander(
            "Review information shared with Gemini"
        ):

            st.caption(
                "Review your professional information "
                "before approving the AI request."
            )

            candidate_data = json.loads(
                prompt.split("Candidate data:", 1)[1]
            )

            st.markdown("**Target role**")

            st.text(candidate_data["target_role"])

            if candidate_data.get("writing_style"):

                st.markdown("**Writing style**")

                st.text(candidate_data["writing_style"])

            facts = candidate_data["resume_facts"]

            for field, value in facts.items():

                label = field.replace("_", " ").title()

                st.markdown(f"**{label}**")

                if isinstance(value, list):

                    if not value:
                        st.caption("Not detected")

                    for item in value:

                        if isinstance(item, dict):

                            for name, detail in item.items():

                                st.text(
                                    f"{name.replace('_', ' ').title()}: {detail}"
                                )

                        else:

                            st.text(str(item))

                elif value is None:

                    st.caption("Not available")

                else:

                    st.text(str(value))

    st.caption(
        "Gemini is an external cloud AI service. "
        "Review the supplied information and "
        "do not submit sensitive personal data."
    )

    consent = st.checkbox(
        "I approve sending the displayed content "
        "to Google Gemini.",
        key=consent_key
    )

    button_label = (
        "Generate AI resume feedback"
        if task == "feedback"
        else "Generate professional summary"
    )

    if st.button(
        button_label,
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

            st.error(
                "Authentication required."
            )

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
            < REQUEST_COOLDOWN
        ):

            st.warning(
                "Please allow at least 10 seconds "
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
                "Generating personalized AI insights..."
            ):

                response = execute_managed_ai(
                    user_id=user_id,
                    task=task,
                    consent=consent,
                    generator=lambda: generate_resume_intelligence(
                        prompt=prompt,
                        task=task,
                        consent=consent
                    )
                )

            if response["success"]:

                st.session_state[result_key] = {
                    "user_id": user_id,
                    "request_hash": request_hash,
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
        or stored["request_hash"] != request_hash
    ):

        st.info(
            "The input has changed. Generate "
            "new results for the current selection."
        )

        return

    response = stored["response"]

    if task == "feedback":

        render_feedback_results(
            response,
            request_scope
        )

        default_title = "AI Resume Feedback"

    else:

        render_summary_results(
            response,
            request_scope
        )

        default_title = "Professional Summary"

    st.divider()

    render_save_ai_result(
        response=response,
        scope=request_scope,
        default_title=default_title
    )

    if st.button(
        "Clear generated result",
        key=f"{request_scope}_clear"
    ):

        st.session_state.pop(
            result_key,
            None
        )

        st.rerun()
        
        


# Render resume feedback generator
def render_feedback_generator(
    context,
    scope,
    user_id
):

    st.subheader(
        "Personalized resume feedback"
    )

    st.caption(
        "Discover strengths and practical "
        "improvement opportunities."
    )

    target_role = st.text_input(
        "Target job role (optional)",
        placeholder="Software Developer",
        max_chars=150,
        key=f"{scope}_feedback_role"
    )

    evidence = st.text_area(
        "Additional professional facts (optional)",
        placeholder=(
            "Add non-sensitive project responsibilities "
            "or achievements that are factually accurate."
        ),
        max_chars=1500,
        key=f"{scope}_feedback_evidence"
    )

    approved_context = {
        **context,
        "additional_user_facts": sanitize_professional_text(
            evidence,
            1500
            )
    }

    prompt = build_feedback_prompt(
        approved_context,
        target_role
    )

    render_ai_generation(
        prompt,
        "feedback",
        scope,
        user_id
    )


# Render professional summary generator
def render_summary_generator(
    context,
    scope,
    user_id
):

    st.subheader(
        "Create your professional summary"
    )

    st.caption(
        "Generate a career introduction using "
        "your existing professional information."
    )

    left, right = st.columns(2)

    with left:

        target_role = st.text_input(
            "Target job role",
            placeholder="Full Stack Developer",
            max_chars=150,
            key=f"{scope}_summary_role"
        )

    with right:

        style = st.selectbox(
            "Writing style",
            options=[
                "Professional",
                "Concise",
                "Fresher-friendly",
                "Technical"
            ],
            key=f"{scope}_summary_style"
        )

    evidence = st.text_area(
        "Additional professional facts (optional)",
        placeholder=(
            "Add verified projects, responsibilities "
            "or qualifications to highlight."
        ),
        max_chars=1500,
        key=f"{scope}_summary_evidence"
    )

    approved_context = {
        **context,
        "additional_user_facts": sanitize_professional_text(
            evidence,
            1500
            )
    }

    prompt = build_summary_prompt(
        approved_context,
        target_role,
        style
    )

    render_ai_generation(
        prompt,
        "summary",
        scope,
        user_id
    )


# Main AI resume intelligence component
def render_ai_resume_intelligence(analysis):

    user = st.session_state.get("user")

    if not user:
        return

    user_id = user["user_id"]

    render_ai_resume_header()

    if not render_ai_status():
        return

    try:

        context = prepare_resume_context(
            analysis
        )

        scope = create_request_scope(
            user_id,
            analysis
        )

    except (ValueError, TypeError, AttributeError):

        st.warning(
            "Complete resume analysis before "
            "using AI intelligence."
        )

        return

    feedback_tab, summary_tab = st.tabs([
        "AI Resume Feedback",
        "Professional Summary"
    ])

    with feedback_tab:

        render_feedback_generator(
            context,
            scope,
            user_id
        )

    with summary_tab:

        render_summary_generator(
            context,
            scope,
            user_id
        )
