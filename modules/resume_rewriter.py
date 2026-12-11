
import hashlib
import json
import time

from html import escape

import streamlit as st

from components.navigation import navigate_to

from components.rewriter_results_ui import (
    render_rewriter_results,
    render_rewriter_chips
)

from services.resume_history_service import (
    fetch_history,
    fetch_analysis
)

from services.match_history_service import (
    fetch_match_history,
    fetch_match
)

from services.ai_rewriter_service import (
    CONTENT_TYPES,
    WRITING_STYLES,
    OUTPUT_FORMATS,
    extract_rewritable_sections,
    prepare_job_context,
    prepare_rewrite_payload,
    generate_rewritten_content
)

from utils.ai_config import (
    validate_ai_config
)

from services.ai_usage_service import (
    execute_managed_ai
)

from components.ai_history_ui import (
    render_save_ai_result
)

REQUEST_COOLDOWN = 10


# Render workspace heading
def render_rewriter_header():

    st.caption("WORKSPACE / RESUME REWRITER")

    st.html("""
        <div class="rc-rw-hero">

            <div class="rc-rw-eyebrow">
                05 / AI WRITING INTELLIGENCE
            </div>

            <div class="rc-rw-title">
                Make every word count.
            </div>

            <div class="rc-rw-description">
                Transform your professional experience
                into clear, compelling and
                opportunity-focused content.
            </div>

        </div>
    """)


# Load saved resume
def load_saved_resume(
    user_id,
    analysis_id
):

    response = fetch_analysis(
        user_id,
        analysis_id
    )

    if not response["success"]:

        st.error(
            response["message"]
        )

        return None

    return response["record"]


# Select a saved resume
def select_saved_resume(
    user_id,
    scope
):

    response = fetch_history(
        user_id
    )

    if not response["success"]:

        st.error(response["message"])

        return None

    records = response["records"]

    if not records:

        st.info(
            "Save a resume analysis before "
            "using saved resume content."
        )

        st.button(
            "Open Resume Analyzer",
            key=f"{scope}_open_analyzer",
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
        "Select saved resume",
        options=list(options),
        format_func=lambda value: options[value],
        key=f"{scope}_resume"
    )

    return load_saved_resume(
        user_id,
        analysis_id
    )


# Select an owned job comparison
def select_saved_job(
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
            "Save a job comparison before using "
            "job-specific resume tailoring."
        )

        st.button(
            "Open Job Matcher",
            key=f"{scope}_open_matcher",
            on_click=navigate_to,
            args=("job_matcher",)
        )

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
        "Select saved job comparison",
        options=list(options),
        format_func=lambda value: options[value],
        key=f"{scope}_job"
    )

    response = fetch_match(
        user_id,
        match_id
    )

    if not response["success"]:

        st.error(response["message"])

        return None

    return response["record"]


# Render selected job information
def render_target_job(record, context):

    score = record.get(
        "compatibility_score"
    )

    display_score = (
        "N/A"
        if score is None
        else f"{float(score):g}%"
    )

    st.html(f"""
        <div class="rc-rw-target">

            <div class="rc-rw-target-label">
                TARGET OPPORTUNITY
            </div>

            <div class="rc-rw-target-layout">

                <div class="rc-rw-target-info">

                    <strong>
                        {escape(context["job_title"])}
                    </strong>

                    <small>
                        {escape(context["company"])}
                    </small>

                </div>

                <div class="rc-rw-target-score">

                    <strong>{display_score}</strong>

                    <small>
                        Saved compatibility
                    </small>

                </div>

            </div>

        </div>
    """)

    st.caption(
        f'Resume: {record["file_name"]} · '
        f'{record["evaluation_type"].title()} evaluation'
    )

    left, right = st.columns(2)

    with left:

        st.markdown("**Recognized matching skills**")

        render_rewriter_chips(
            context["matched_skills"]
        )

    with right:

        st.markdown("**Potential skill gaps**")

        render_rewriter_chips(
            context["missing_skills"],
            "warning"
        )


# Select editable resume content
def render_source_content(
    resume_record,
    scope
):

    original = ""

    known_skills = []

    source_key = "manual"

    if resume_record:

        analysis = resume_record[
            "analysis_json"
        ]

        known_skills = analysis.get(
            "skills", []
        )

        sections = extract_rewritable_sections(
            analysis
        )

        options = [
            "Enter custom content",
            *sections.keys()
        ]

        selection = st.selectbox(
            "Select resume section",
            options=options,
            key=(
                f"{scope}_section_"
                f'{resume_record["analysis_id"]}'
            )
        )

        original = sections.get(
            selection,
            ""
        )

        source_key = hashlib.sha256(
            (
                str(resume_record["analysis_id"])
                + selection
                + original
            ).encode("utf-8")
        ).hexdigest()[:16]

    content = st.text_area(
        "Original resume content",
        value=original,
        placeholder=(
            "Paste your original project description, "
            "experience or professional summary..."
        ),
        height=230,
        max_chars=5000,
        key=f"{scope}_original_{source_key}"
    )

    return content, known_skills


# Render readable information preview
def render_preview_field(label, value):

    if isinstance(value, list):

        display = ", ".join(
            str(item)
            for item in value
        ) or "Not detected"

    elif value is None:

        display = "Not available"

    else:

        display = str(value) or "Not provided"

    st.html(f"""
        <div class="rc-rw-preview-field">

            <div class="rc-rw-preview-label">
                {escape(label)}
            </div>

            <div class="rc-rw-preview-value">
                {escape(display)}
            </div>

        </div>
    """)


# Preview exact candidate data
def render_rewriter_preview(
    payload,
    scope
):

    with st.container(
        key=f"{scope}_preview"
    ):

        with st.expander(
            "Review information shared with Gemini"
        ):

            st.caption(
                "Only the professional information "
                "shown below and internal rewriting "
                "instructions will be submitted."
            )

            for field, value in payload.items():

                if field == "job_context":
                    continue

                render_preview_field(
                    field.replace("_", " ").title(),
                    value
                )

            job_context = payload.get(
                "job_context"
            )

            if job_context:

                st.markdown(
                    "**Target job information**"
                )

                for field, value in job_context.items():

                    render_preview_field(
                        field.replace("_", " ").title(),
                        value
                    )

    st.caption(
        "Google Gemini processes this information "
        "externally. Do not submit confidential "
        "or sensitive personal information."
    )


# Clear a generated result
def clear_rewriter_result(result_key):

    st.session_state.pop(
        result_key,
        None
    )


# Generate and display rewritten content
def render_generation_controls(
    user_id,
    payload,
    scope
):

    payload_json = json.dumps(
        payload,
        sort_keys=True,
        ensure_ascii=False
    )

    fingerprint = hashlib.sha256(
        payload_json.encode("utf-8")
    ).hexdigest()[:16]

    request_scope = (
        f"{scope}_{fingerprint}"
    )

    result_key = f"{scope}_result"

    render_rewriter_preview(
        payload,
        request_scope
    )

    consent = st.checkbox(
        "I approve sharing this information "
        "with Google Gemini.",
        key=f"{request_scope}_consent"
    )

    if st.button(
        "Generate improved content ↗",
        type="primary",
        disabled=not consent,
        key=f"{request_scope}_generate",
        use_container_width=True
    ):

        user = st.session_state.get(
            "user"
        )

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

        previous_request = st.session_state.get(
            cooldown_key
        )

        if (
            previous_request is not None
            and current_time - previous_request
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
                "Improving your resume content..."
            ):

                task = (
                    "job_tailoring"
                    if payload.get("job_context")
                    else "smart_rewrite"
                )

                response = execute_managed_ai(
                    user_id=user_id,
                    task=task,
                    consent=consent,
                    generator=lambda: generate_rewritten_content(
                        payload,
                        consent=consent
                    )
                )

            if response["success"]:

                generation = time.monotonic_ns()

                st.session_state[result_key] = {
                    "user_id": user_id,
                    "fingerprint": fingerprint,
                    "generation": generation,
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
            "Your input has changed. "
            "Generate new content to continue."
        )

        return

    st.divider()

    response = stored["response"]

    generation_scope = (
        f'{request_scope}_'
        f'{stored["generation"]}'
    )

    render_rewriter_results(
        response,
        scope=generation_scope
    )

    default_title = (
        "Job-Specific Tailoring"
        if payload.get("job_context")
        else "Smart Rewrite"
    )

    st.divider()

    render_save_ai_result(
        response=response,
        scope=generation_scope,
        default_title=default_title
    )
    
    st.button(
        "Clear generated content",
        key=f"{request_scope}_clear",
        on_click=clear_rewriter_result,
        args=(result_key,)
    )


# Render content customization controls
def render_rewriter_form(
    user_id,
    scope,
    resume_record=None,
    job_context=None
):

    with st.container(
        key="rewriter_form_panel"
    ):

        st.subheader(
            "Customize your content"
        )

        original, known_skills = (
            render_source_content(
                resume_record,
                scope
            )
        )

        left, right = st.columns(2)

        with left:

            content_type = st.selectbox(
                "Content type",
                options=CONTENT_TYPES,
                key=f"{scope}_content_type"
            )

        with right:

            style = st.selectbox(
                "Writing style",
                options=WRITING_STYLES,
                key=f"{scope}_style"
            )

        output_format = st.radio(
            "Output format",
            options=OUTPUT_FORMATS,
            horizontal=True,
            key=f"{scope}_format"
        )

        if job_context:

            target_role = job_context[
                "job_title"
            ]

            st.caption(
                f"Target role: {target_role}"
            )

        else:

            target_role = st.text_input(
                "Target role (optional)",
                placeholder="Full Stack Developer",
                max_chars=150,
                key=f"{scope}_role"
            )

        additional_facts = st.text_area(
            "Additional verified facts (optional)",
            placeholder=(
                "Add genuine responsibilities, "
                "technologies or achievements..."
            ),
            max_chars=1500,
            height=120,
            key=f"{scope}_facts"
        )

        if len(original.strip()) < 20:

            st.info(
                "Enter at least 20 characters "
                "to begin rewriting."
            )

            return

        try:

            payload = prepare_rewrite_payload(
                original_content=original,
                content_type=content_type,
                style=style,
                output_format=output_format,
                target_role=target_role,
                additional_facts=additional_facts,
                known_skills=known_skills,
                job_context=job_context
            )

        except ValueError as error:

            st.warning(str(error))

            return

        render_generation_controls(
            user_id,
            payload,
            scope
        )


# Render smart rewriting mode
def render_smart_rewrite(user_id):

    scope = f"rewriter_smart_{user_id}"

    source = st.radio(
        "Content source",
        options=[
            "Enter content manually",
            "Use saved resume"
        ],
        horizontal=True,
        key=f"{scope}_source"
    )

    resume_record = None

    if source == "Use saved resume":

        resume_record = select_saved_resume(
            user_id,
            scope
        )

        if resume_record is None:
            return

        scope = (
            f'{scope}_'
            f'{resume_record["analysis_id"]}'
        )

    else:

        scope = f"{scope}_manual"

    render_rewriter_form(
        user_id,
        scope,
        resume_record=resume_record
    )


# Render job tailoring mode
def render_job_tailoring(user_id):

    scope = f"rewriter_tailoring_{user_id}"

    job_record = select_saved_job(
        user_id,
        scope
    )

    if job_record is None:
        return

    match_result = job_record[
        "match_json"
    ]

    try:

        context = prepare_job_context(
            match_result
        )

    except ValueError as error:

        st.error(str(error))

        return

    resume_record = load_saved_resume(
        user_id,
        job_record["analysis_id"]
    )

    if resume_record is None:
        return

    render_target_job(
        job_record,
        context
    )

    scope = (
        f'{scope}_{job_record["match_id"]}'
    )

    render_rewriter_form(
        user_id,
        scope,
        resume_record=resume_record,
        job_context=context
    )


# Main Resume Rewriter workspace
def render_resume_rewriter():

    user = st.session_state.get(
        "user"
    )

    if not user:
        st.stop()

    user_id = user["user_id"]

    st.button(
        "← Back to overview",
        key="rewriter_back",
        on_click=navigate_to,
        args=("dashboard",)
    )

    render_rewriter_header()

    configuration = validate_ai_config()

    if not configuration["success"]:

        st.info(
            configuration["message"]
        )

        return

    st.caption(
        f'AI provider: Google Gemini · '
        f'{configuration["model"]}'
    )

    mode = st.radio(
        "Rewriting mode",
        options=[
            "Smart Rewrite",
            "Job-Specific Tailoring"
        ],
        horizontal=True,
        key=f"rewriter_mode_{user_id}"
    )

    if mode == "Smart Rewrite":

        render_smart_rewrite(
            user_id
        )

    else:

        render_job_tailoring(
            user_id
        )
