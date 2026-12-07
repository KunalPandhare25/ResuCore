
from html import escape

import streamlit as st

from services.resume_history_service import (
    fetch_history,
    fetch_analysis,
    remove_analysis,
    fetch_statistics
)

from components.resume_results_ui import (
    render_intelligence_results
)

from components.navigation import navigate_to


# Format saved date
def format_date(value):

    if hasattr(value, "strftime"):

        return value.strftime(
            "%d %b %Y, %I:%M %p"
        )

    return str(value or "Unknown")


# Render history heading
def render_history_header():

    st.html("""
        <div class="rc-history-hero">

            <div class="rc-history-label">
                YOUR CAREER WORKSPACE
            </div>

            <div class="rc-history-title">
                Your resume journey.
            </div>

            <div class="rc-history-description">
                Access and manage your previously
                analyzed resumes.
            </div>

        </div>
    """)


# Render history statistics
def render_history_metrics(user_id):

    response = fetch_statistics(user_id)

    if not response["success"]:

        st.warning(response["message"])
        return

    stats = response["statistics"]

    has_resumes = stats["total_resumes"] > 0

    metrics = [
        (
            "Saved resumes",
            stats["total_resumes"]
        ),
        (
            "Latest skills detected",
            stats["latest_skills"]
            if has_resumes else "—"
        ),
        (
            "Latest profile coverage",
            f"{stats['latest_coverage']:g}%"
            if has_resumes else "—"
        )
    ]

    with st.container(key="history_metrics"):

        columns = st.columns(3)

        for column, metric in zip(
            columns,
            metrics
        ):

            with column:

                st.metric(
                    metric[0],
                    metric[1]
                )


# Open saved analysis
def open_saved_analysis(analysis_id):

    st.session_state[
        "history_selected_analysis"
    ] = analysis_id


# Close saved analysis
def close_saved_analysis():

    st.session_state.pop(
        "history_selected_analysis",
        None
    )


# Request deletion confirmation
def request_delete(analysis_id):

    st.session_state[
        "history_delete_target"
    ] = analysis_id


# Cancel deletion
def cancel_delete():

    st.session_state.pop(
        "history_delete_target",
        None
    )


# Render saved resume card
def render_resume_history_card(record):

    analysis_id = record["analysis_id"]

    filename = escape(
        record["file_name"]
    )

    file_type = escape(
        record["file_type"]
    )

    date = escape(
        format_date(record["updated_at"])
    )

    coverage = float(
        record["profile_coverage"]
    )

    with st.container(
        key=f"history_card_{analysis_id}"
    ):

        st.html(f"""
            <div class="rc-history-card-header">

                <div class="rc-history-icon">
                    ◫
                </div>

                <div class="rc-history-card-info">

                    <div class="rc-history-filename">
                        {filename}
                    </div>

                    <div class="rc-history-meta">
                        {file_type} ·
                        {record["total_skills"]} skills ·
                        {record["word_count"]} words
                    </div>

                    <div class="rc-history-date">
                        Updated {date}
                    </div>

                </div>

                <div class="rc-history-coverage">

                    <strong>
                        {coverage:g}%
                    </strong>

                    <small>
                        Coverage
                    </small>

                </div>

            </div>
        """)

        left, right = st.columns(
            [3, 1]
        )

        with left:

            st.button(
                "View analysis ↗",
                key=f"view_analysis_{analysis_id}",
                type="primary",
                use_container_width=True,
                on_click=open_saved_analysis,
                args=(analysis_id,)
            )

        with right:

            st.button(
                "Delete",
                key=f"delete_analysis_{analysis_id}",
                use_container_width=True,
                on_click=request_delete,
                args=(analysis_id,)
            )


# Delete confirmation popup
@st.dialog("Delete resume?", dismissible=False)
def render_delete_confirmation(user_id, records):

    target = st.session_state.get("history_delete_target")

    if target is None:
        return

    record = next(
        (
            item for item in records
            if item["analysis_id"] == target
        ),
        None
    )

    if record is None:
        cancel_delete()
        st.rerun()

    st.html(f"""
        <div class="rc-delete-content">

            <div class="rc-delete-description">
                Are you sure you want to remove
                this saved resume analysis?
            </div>

            <div class="rc-delete-file">

                <div class="rc-delete-file-icon">
                    ◫
                </div>

                <div class="rc-delete-file-info">

                    <div class="rc-delete-file-name">
                        {escape(record["file_name"])}
                    </div>

                    <div class="rc-delete-file-caption">
                        Saved resume analysis
                    </div>

                </div>

            </div>

            <div class="rc-delete-warning">
                This action cannot be undone.
            </div>

        </div>
    """)

    with st.container(key="delete_modal_actions"):

        left, right = st.columns(2)

        with left:

            cancelled = st.button(
                "Cancel",
                key="cancel_history_delete",
                use_container_width=True
            )

        with right:

            confirmed = st.button(
                "Delete resume",
                key="confirm_history_delete",
                type="primary",
                use_container_width=True
            )

    if cancelled:

        cancel_delete()
        st.rerun()

    if confirmed:

        user = st.session_state.get("user")

        if not user or user["user_id"] != user_id:

            cancel_delete()
            st.rerun()

        response = remove_analysis(user_id, target)

        if response["success"]:

            cancel_delete()
            close_saved_analysis()

            st.session_state["history_success_message"] = (
                response["message"]
            )

            st.rerun()

        else:

            st.error(response["message"])
            

# Render previously saved analysis
def render_saved_analysis(user_id, analysis_id):

    st.button(
        "← Back to resume history",
        key="close_saved_analysis",
        on_click=close_saved_analysis
    )

    response = fetch_analysis(
        user_id,
        analysis_id
    )

    if not response["success"]:

        st.error(response["message"])
        return

    record = response["record"]

    st.title(record["file_name"])

    st.caption(
        "Saved analysis · "
        + format_date(record["updated_at"])
    )

    render_intelligence_results(
        record["analysis_json"]
    )


# Render empty resume history
def render_empty_history():

    st.html("""
        <div class="rc-empty-state">

            <div class="rc-empty-icon">◷</div>

            <h3>No saved resumes yet.</h3>

            <p>
                Analyze a resume and save your
                professional profile to build
                your personal career history.
            </p>

        </div>
    """)

    st.button(
        "Analyze your first resume ↗",
        key="history_start_resume",
        type="primary",
        on_click=navigate_to,
        args=("resume_analyzer",)
    )


# Main resume history component
def render_resume_history():

    user = st.session_state.get("user")

    if not user:
        st.stop()

    user_id = user["user_id"]

    message = st.session_state.pop(
        "history_success_message",
        None
    )

    if message:

        st.success(message)

    selected = st.session_state.get(
        "history_selected_analysis"
    )

    if selected is not None:

        render_saved_analysis(
            user_id,
            selected
        )

        return

    render_history_header()

    render_history_metrics(user_id)

    st.subheader("Resume analysis history")

    response = fetch_history(user_id)

    if not response["success"]:

        st.error(response["message"])
        return

    records = response["records"]

    if not records:

        render_empty_history()
        return

    if st.session_state.get("history_delete_target") is not None:
        
        render_delete_confirmation(
        user_id,
        records
    )

    search = st.text_input(
        "Search resume history",
        placeholder="Search by resume filename...",
        key="history_search"
    )

    filtered_records = [

        record for record in records

        if search.lower().strip()
        in record["file_name"].lower()
    ]

    st.caption(
        f"{len(filtered_records)} saved analyses found"
    )

    if not filtered_records:

        st.info("No matching resumes found.")
        return

    for record in filtered_records:

        render_resume_history_card(
            record
        )
