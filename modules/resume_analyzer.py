
import hashlib

import streamlit as st

from services.resume_service import extract_resume

from services.nlp_service import analyze_resume_text

from services.profile_service import build_professional_profile

from components.navigation import navigate_to

from components.resume_results_ui import (
    render_intelligence_results
)

from services.resume_history_service import save_analysis

from services.ats_service import analyze_ats

from components.ai_resume_ui import (
    render_ai_resume_intelligence
)

# Render page header
def render_resume_header():

    st.caption("WORKSPACE / RESUME ANALYZER")

    st.html("""
        <div class="rc-resume-hero">

            <div class="rc-resume-eyebrow">
                01 / RESUME INTELLIGENCE
            </div>

            <div class="rc-resume-title">
                Every opportunity starts
                with your resume.
            </div>

            <div class="rc-resume-description">
                Upload your resume and discover
                the information behind your
                professional profile.
            </div>

        </div>
    """)


# Render extraction information
def render_process_info():

    st.html("""
        <div class="rc-resume-info">

            <h3>How it works</h3>

            <div class="rc-process-item">

                <div class="rc-process-icon">◇</div>

                <div>
                    <strong>File validation</strong>
                    <small>
                        Check document format and size.
                    </small>
                </div>

            </div>

            <div class="rc-process-item">

                <div class="rc-process-icon">◫</div>

                <div>
                    <strong>Text extraction</strong>
                    <small>
                        Read and normalize resume content.
                    </small>
                </div>

            </div>

            <div class="rc-process-item">

                <div class="rc-process-icon">✦</div>

                <div>
                    <strong>NLP intelligence</strong>
                    <small>
                        Identify skills, contacts
                        and resume sections.
                    </small>
                </div>

            </div>

        </div>
    """)


# Clear previous resume analysis
def clear_resume_results():

    st.session_state.pop(
        "resume_extraction",
        None
    )

    st.session_state.pop(
        "resume_intelligence",
        None
    )

    st.session_state.pop(
        "processed_resume_text",
        None
    )


# Render upload section
def render_upload_section():

    with st.container(key="resume_upload"):

        left, right = st.columns(
            [1.25, 1],
            gap="large"
        )

        with left:

            st.subheader("Upload your resume")

            st.caption(
                "PDF or DOCX · Maximum 10 MB"
            )

            uploaded_file = st.file_uploader(
                "Choose a resume",
                type=["pdf", "docx"],
                accept_multiple_files=False,
                key="resume_file",
                label_visibility="collapsed"
            )

            file_bytes = None
            file_signature = None

            if uploaded_file is not None:

                file_bytes = uploaded_file.getvalue()

                file_signature = (
                    uploaded_file.name,
                    hashlib.sha256(
                        file_bytes
                    ).hexdigest()
                )

                st.caption(
                    f"Selected: {uploaded_file.name}"
                )

            previous_signature = st.session_state.get(
                "resume_file_signature"
            )

            if previous_signature != file_signature:

                clear_resume_results()

                st.session_state[
                    "resume_file_signature"
                ] = file_signature

            submitted = st.button(
                "Extract resume data ↗",
                type="primary",
                use_container_width=True,
                disabled=uploaded_file is None,
                key="extract_resume_button"
            )

            if submitted:

                clear_resume_results()

                with st.spinner(
                    "Reading your resume..."
                ):

                    result = extract_resume(
                        uploaded_file.name,
                        file_bytes
                    )

                if result["success"]:

                    st.session_state[
                        "resume_extraction"
                    ] = result

                    st.success(
                        result["message"]
                    )

                else:

                    st.error(
                        result["message"]
                    )

        with right:

            render_process_info()


# Render document statistics
def render_document_metrics(result):

    st.subheader("Document overview")

    page_count = result["page_count"]

    metrics = [
        (
            "File type",
            result["file_type"]
        ),
        (
            "Pages",
            page_count
            if page_count is not None
            else "N/A"
        ),
        (
            "Words",
            result["word_count"]
        ),
        (
            "Characters",
            result["character_count"]
        )
    ]

    with st.container(key="resume_metrics"):

        columns = st.columns(4)

        for column, metric in zip(
            columns,
            metrics
        ):

            with column:

                st.metric(
                    metric[0],
                    metric[1]
                )


# Render extracted resume content
def render_extraction_results(result):

    st.divider()

    render_document_metrics(result)

    with st.expander(
        "View extracted resume content",
        expanded=False
    ):

        st.text_area(
            "Resume text",
            value=result["raw_text"],
            height=350,
            disabled=True,
            label_visibility="collapsed"
        )

        st.download_button(
            label="Download extracted text",
            data=result["raw_text"],
            file_name="resume_extracted.txt",
            mime="text/plain",
            use_container_width=True
        )

# Save analyzed resume
def render_save_analysis(extraction, analysis):

    st.subheader("Save your professional profile")

    st.caption(
        "Save your extracted resume content and "
        "analysis to your personal account history. "
        "You can delete it later."
    )

    user = st.session_state.get("user")

    signature = st.session_state.get(
        "resume_file_signature"
    )

    if not user or not signature:
        return

    file_hash = signature[1]

    with st.container(key="save_resume_panel"):

        saved = st.button(
            "Save analysis to history ↗",
            key="save_resume_analysis",
            type="primary",
            use_container_width=True
        )

        if saved:

            with st.spinner(
                "Saving your professional profile..."
            ):

                response = save_analysis(
                    user["user_id"],
                    extraction,
                    analysis,
                    file_hash
                )

            if response["success"]:

                st.success(response["message"])

            else:

                st.error(response["message"])

        st.button(
            "View resume history ↗",
            key="open_resume_history",
            use_container_width=True,
            on_click=navigate_to,
            args=("profile",)
        )
        
        

# Run NLP, profile and ATS processing
def render_nlp_analysis(result):

    st.subheader("Intelligent resume analysis")

    st.caption(
        "Discover your skills, professional profile "
        "and estimated ATS compatibility."
    )

    submitted = st.button(
        "Run complete resume analysis ↗",
        key="run_nlp_analysis",
        type="primary",
        use_container_width=True
    )

    if submitted:

        st.session_state.pop(
            "resume_intelligence",
            None
        )

        st.session_state.pop(
            "processed_resume_text",
            None
        )

        try:

            with st.spinner(
                "Analyzing your resume..."
            ):

                analysis = analyze_resume_text(
                    result["raw_text"]
                )

                if analysis["success"]:

                    profile = build_professional_profile(
                        analysis
                    )

                    analysis["professional_profile"] = (
                        profile
                    )

                    analysis["ats_analysis"] = (
                        analyze_ats(analysis)
                    )

            if analysis["success"]:

                st.session_state[
                    "resume_intelligence"
                ] = analysis

                st.success(
                    "Resume analysis completed."
                )

            else:

                st.error(
                    analysis["message"]
                )

        except Exception as error:

            st.error(
                f"Resume analysis failed: "
                f"{type(error).__name__}."
            )

    # Retrieve completed analysis
    analysis = st.session_state.get(
        "resume_intelligence"
    )

    # Display analysis results
    if analysis:

        render_intelligence_results(
            analysis
        )

        if analysis.get("professional_profile"):

            render_save_analysis(
                result,
                analysis
            )

            st.divider()

            render_ai_resume_intelligence(
                analysis
            )


# Render empty state
def render_resume_empty_state():

    st.html("""
        <div class="rc-resume-empty">

            <div class="rc-empty-icon">◫</div>

            <h3>
                Your resume journey starts here.
            </h3>

            <p>
                Upload a PDF or DOCX resume
                to begin discovering your
                professional information.
            </p>

        </div>
    """)


# Resume Analyzer module
def render_resume_analyzer():

    if not st.session_state.get("user"):
        st.stop()

    st.button(
        "← Back to overview",
        key="resume_back",
        on_click=navigate_to,
        args=("dashboard",)
    )

    render_resume_header()

    render_upload_section()

    result = st.session_state.get(
        "resume_extraction"
    )

    if result:

        render_extraction_results(result)

        render_nlp_analysis(result)

    else:

        render_resume_empty_state()
