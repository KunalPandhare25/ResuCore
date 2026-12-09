import streamlit as st

from components.navigation import navigate_to

from components.match_results_ui import render_match_results

from services.resume_history_service import fetch_history, fetch_analysis

from services.job_service import analyze_job_description

from services.matching_service import match_resume_to_job

from services.match_history_service import save_match

from services.compatibility_service import (
    build_compatibility_intelligence
)

# Render job matcher heading
def render_job_matcher_header():

    st.caption("WORKSPACE / JOB MATCHER")

    st.html("""
        <div class="rc-match-hero">

            <div class="rc-match-eyebrow">
                02 / OPPORTUNITY INTELLIGENCE
            </div>

            <div class="rc-match-title">
                Find where you fit.
            </div>

            <div class="rc-match-description">
                Discover how your professional profile
                aligns with your next opportunity.
            </div>

        </div>
    """)


# Render empty resume state
def render_no_saved_resumes():

    st.html("""
        <div class="rc-empty-state">

            <div class="rc-empty-icon">◫</div>

            <h3>Start with your resume.</h3>

            <p>
                Analyze and save a resume before
                comparing it with a job opportunity.
            </p>

        </div>
    """)

    st.button(
        "Go to Resume Analyzer",
        type="primary",
        key="matcher_open_analyzer",
        on_click=navigate_to,
        args=("resume_analyzer",),
    )


# Process selected resume and job details
def process_job_match(
    user_id, analysis_id, title, company, description, include_semantic=True
):

    job = analyze_job_description(title, company, description)

    if not job["success"]:
        return job

    response = fetch_analysis(user_id, analysis_id)

    if not response["success"]:
        return response

    record = response["record"]

    resume_analysis = record["analysis_json"]

    result = match_resume_to_job(
        resume_analysis, job, include_semantic=include_semantic
    )

    if result["success"]:

        result["resume_analysis_id"] = analysis_id

        result["resume_filename"] = record["file_name"]

    return result


# Render job matching form
def render_matching_form(user_id, records):

    resume_options = {
        record["analysis_id"]: (
            f'{record["file_name"]} '
            f'· {record["total_skills"]} skills'
            f' · #{record["analysis_id"]}'
        )
        for record in records
    }

    with st.container(key="job_match_form_panel"):

        st.subheader("Compare your resume")

        st.caption("Choose a saved resume and enter " "the details of your target job.")

        with st.form("job_match_form"):

            analysis_id = st.selectbox(
                "Select saved resume",
                options=list(resume_options.keys()),
                format_func=lambda value: (resume_options[value]),
                key="matcher_resume_selection",
            )

            left, right = st.columns(2)

            with left:

                title = st.text_input(
                    "Job title", placeholder="Full Stack Developer", max_chars=150
                )

            with right:

                company = st.text_input(
                    "Company name (optional)", placeholder="Company name", max_chars=150
                )

            description = st.text_area(
                "Job description",
                placeholder=(
                    "Paste job responsibilities, "
                    "qualifications and required skills..."
                ),
                height=230,
                max_chars=30000,
            )

            include_semantic = st.checkbox(
                "Enable AI-powered semantic matching",
                value=True,
                help=(
                    "Compare the contextual meaning of your "
                    "resume and job description using a "
                    "locally running AI model."
                ),
            )

            submitted = st.form_submit_button(
                "Analyze job compatibility ↗", type="primary", use_container_width=True
            )

        if submitted:

            st.session_state.pop("job_match_result", None)

            st.session_state.pop("active_match_processed_job_description", None)

            try:

                with st.spinner("Comparing resume and job description..."):

                    result = process_job_match(
                        user_id,
                        analysis_id,
                        title,
                        company,
                        description,
                        include_semantic=include_semantic,
                    )

                if result["success"]:

                    st.session_state["job_match_result"] = {
                        "user_id": user_id,
                        "result": result,
                    }

                    st.success("Job compatibility analysis completed.")

                else:

                    st.error(result["message"])

            except Exception as error:

                st.error("Job matching failed: " f"{type(error).__name__}.")



# Save completed comparison
def render_save_match(user_id, result):

    st.divider()

    with st.container(key="save_match_panel"):

        st.subheader("Keep track of your opportunities")

        st.caption(
            "Save this comparison to revisit your "
            "job compatibility and skill gaps."
        )

        left, right = st.columns(2)

        with left:

            if st.button(
                "Save comparison to history",
                type="primary",
                key="save_job_match",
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

                response = save_match(
                    user_id,
                    result
                )

                if response["success"]:

                    st.success(
                        response["message"]
                    )

                else:

                    st.error(
                        response["message"]
                    )

        with right:

            st.button(
                "View saved comparisons",
                key="open_job_match_history",
                use_container_width=True,
                on_click=navigate_to,
                args=("profile",)
            )


# Render last completed match
def render_current_match(user_id, records):

    stored = st.session_state.get("job_match_result")

    if not stored:
        return

    if stored["user_id"] != user_id:

        st.session_state.pop("job_match_result", None)

        return

    result = stored["result"]

    available_ids = {
        record["analysis_id"]
        for record in records
    }

    if result["resume_analysis_id"] not in available_ids:

        st.session_state.pop("job_match_result", None)

        return

    # Generate missing compatibility analysis
    if not result.get("compatibility"):

        result["compatibility"] = (
            build_compatibility_intelligence(result)
        )

    st.divider()

    st.caption(
        "Last completed comparison · "
        f'{result["resume_filename"]}'
    )

    render_match_results(
        result,
        key_prefix="active_match"
    )

    render_save_match(
        user_id,
        result
    )

    if st.button(
        "Clear matching results",
        key="clear_job_match"
    ):

        st.session_state.pop(
            "job_match_result",
            None
        )

        st.session_state.pop(
            "active_match_processed_job_description",
            None
        )

        st.rerun()

# Main Job Matcher module
def render_job_matcher():

    user = st.session_state.get("user")

    if not user:
        st.stop()

    user_id = user["user_id"]

    st.button(
        "← Back to overview",
        key="matcher_back",
        on_click=navigate_to,
        args=("dashboard",),
    )

    render_job_matcher_header()

    response = fetch_history(user_id)

    if not response["success"]:

        st.error(response["message"])
        return

    records = response["records"]

    if not records:

        st.session_state.pop("job_match_result", None)

        render_no_saved_resumes()

        return

    render_matching_form(user_id, records)

    render_current_match(user_id, records)
