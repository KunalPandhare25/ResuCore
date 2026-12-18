import json

from html import escape

import streamlit as st

from services.career_history_service import (
    REPORT_LABELS,
    save_career_report,
    fetch_career_history,
    fetch_career_report,
    remove_career_report,
    fetch_career_statistics,
    fetch_career_score_history
)

from components.career_progress_ui import (
    render_roadmap_progress
)


# Render save report controls
def render_save_career_report(
    report_type,
    result,
    scope,
    default_title
):

    user = st.session_state.get("user")

    if not user:

        return

    saved_key = f"{scope}_saved_career_report"

    with st.container(
        key=f"{scope}_career_save_panel"
    ):

        st.subheader("Save your career insights")

        st.caption(
            "Keep this report in your personal "
            "career development history."
        )

        if st.session_state.get(saved_key):

            st.success(
                "This report has already been saved."
            )

            return

        title = st.text_input(

            "Career report title",

            value=default_title[:150],

            max_chars=150,

            key=f"{scope}_career_title"
        )

        approved = st.checkbox(

            "Save this report in my career history.",

            key=f"{scope}_career_save_consent"
        )

        if st.button(

            "Save career report",

            key=f"{scope}_career_save_button",

            type="primary",

            disabled=not approved,

            use_container_width=True
        ):

            response = save_career_report(
                user_id=user["user_id"],
                report_type=report_type,
                result=result,
                title=title
            )

            if response["success"]:

                st.session_state[saved_key] = (
                    response["report_id"]
                )

                st.rerun()

            else:

                st.error(response["message"])


# Render career dashboard statistics
def render_career_history_statistics(user_id):

    response = fetch_career_statistics(
        user_id
    )

    if not response["success"]:

        st.warning(response["message"])

        return

    stats = response["statistics"]

    st.html("""
        <div class="rc-ch-hero">

            <div class="rc-ch-eyebrow">
                ✦ CAREER DEVELOPMENT HISTORY
            </div>

            <div class="rc-ch-hero-title">
                Your progress. Your possibilities.
            </div>

            <p>
                Manage your saved career insights,
                learning roadmaps and preparation assessments.
            </p>

        </div>
    """)

    metrics = [

        (
            "CAREER REPORTS",
            stats["total_reports"]
        ),

        (
            "LEARNING ROADMAPS",
            stats["total_roadmaps"]
        ),

        (
            "CAREER ASSESSMENTS",
            stats["total_assessments"]
        ),

        (
            "COMPLETED MILESTONES",
            stats["completed_milestones"]
        )
    ]

    cards = "".join(

        f"""
        <div class="rc-ch-metric">

            <div class="rc-ch-label">
                {escape(label)}
            </div>

            <strong>{value}</strong>

        </div>
        """

        for label, value in metrics
    )

    st.html(
        '<div class="rc-ch-metrics-four">'
        + cards
        + "</div>"
    )


# Render a saved career report card
def render_career_history_card(record):

    report_id = record["report_id"]

    report_type = record["report_type"]

    label = REPORT_LABELS.get(
        report_type,
        report_type
    )

    score = record.get("score")

    score_display = (

        f"{float(score):g}%"

        if score is not None

        else "Saved"
    )

    created = record["created_at"].strftime(
        "%d %b %Y"
    )

    with st.container(
        key=f"career_history_card_{report_id}"
    ):

        st.html(f"""
            <div class="rc-ch-report">

                <div class="rc-ch-report-info">

                    <div class="rc-ch-label">
                        {escape(label)}
                    </div>

                    <strong>
                        {escape(record["title"])}
                    </strong>

                    <small>
                        {escape(record.get("target_role") or "Career development")}
                        · {created}
                    </small>

                </div>

                <div class="rc-ch-report-score">
                    {score_display}
                </div>

            </div>
        """)

        left, right = st.columns([3, 1])

        with left:

            if st.button(

                "View report",

                key=f"career_view_{report_id}",

                type="primary",

                use_container_width=True
            ):

                st.session_state[
                    "selected_career_report"
                ] = report_id

                st.rerun()

        with right:

            if st.button(

                "Delete",

                key=f"career_delete_{report_id}",

                use_container_width=True
            ):

                st.session_state[
                    "career_delete_target"
                ] = report_id

                st.rerun()


# Render saved report text recursively
def render_saved_report_data(data):

    if isinstance(data, dict):

        for key, value in data.items():

            if key in {
                "success",
                "version",
                "usage",
                "model",
                "provider",
                "message"
            }:

                continue

            label = key.replace("_", " ").title()

            st.markdown(f"**{escape(label)}**")

            render_saved_report_data(value)

    elif isinstance(data, list):

        if not data:

            st.caption("No items available.")

        elif all(
            not isinstance(item, (dict, list))
            for item in data
        ):

            chips = "".join(
                f'<span class="rc-ch-chip">'
                f'{escape(str(item))}</span>'
                for item in data
            )

            st.html(
                '<div class="rc-ch-chips">'
                + chips
                + "</div>"
            )

        else:

            for index, item in enumerate(
                data,
                start=1
            ):

                with st.expander(f"Details {index}"):

                    render_saved_report_data(item)

    else:

        st.text(
            str(data)
            if data is not None
            else "Not available"
        )


# Render selected career report
def render_saved_career_report(
    user_id,
    report_id
):

    if st.button(

        "← Back to career history",

        key="back_to_career_history"
    ):

        st.session_state.pop(
            "selected_career_report",
            None
        )

        st.rerun()

    response = fetch_career_report(
        user_id,
        report_id
    )

    if not response["success"]:

        st.error(response["message"])

        return

    record = response["record"]

    report = record["report_json"]

    st.subheader(record["title"])

    st.caption(
        REPORT_LABELS.get(
            record["report_type"],
            record["report_type"]
        )
    )

    scope = f"saved_career_{report_id}"

    # Import renderers locally to avoid circular imports
    if record["report_type"] == "learning_roadmap":

        progress_tab, report_tab = st.tabs([
            "Learning progress",
            "Original roadmap"
        ])

        with progress_tab:

            render_roadmap_progress(
                user_id,
                report_id
            )

        with report_tab:

            from components.career_gap_results_ui import (
                render_learning_roadmap
            )

            render_learning_roadmap(
                report,
                scope
            )

    elif record["report_type"] == "career_gap":

        from components.career_gap_results_ui import (
            render_career_gap_results
        )

        render_career_gap_results(
            report,
            scope
        )

    elif record["report_type"] == "career_paths":

        from components.career_path_results_ui import (
            render_career_predictions
        )

        render_career_predictions(
            report,
            scope
        )

    elif record["report_type"] in (
        "reality_check",
        "job_readiness"
    ):

        from components.career_assessment_ui import (
            render_local_assessment
        )

        render_local_assessment(
            report,
            scope
        )

    elif record["report_type"] in (
        "reality_guidance",
        "readiness_guidance"
    ):

        from components.career_assessment_ui import (
            render_assessment_guidance
        )

        render_assessment_guidance(
            report,
            scope
        )

    else:

        render_saved_report_data(
            report.get("data", report)
        )

    st.download_button(

        "Download saved career report (JSON)",

        data=json.dumps(
            report,
            ensure_ascii=False,
            indent=4
        ),

        file_name=(
            f'resucore_{record["report_type"]}_'
            f'{report_id}.json'
        ),

        mime="application/json",

        key=f"{scope}_full_report_download",

        use_container_width=True
    )


# Confirm career report deletion
@st.dialog(
    "Delete career report?",
    dismissible=False
)
def render_career_delete_dialog(
    user_id,
    record
):

    st.write(
        "This will permanently delete the "
        "selected career report."
    )

    st.text(record["title"])

    if record["report_type"] == "learning_roadmap":

        st.warning(
            "The learning roadmap and all its "
            "saved milestone progress will be deleted."
        )

    left, right = st.columns(2)

    with left:

        if st.button(

            "Cancel",

            key="cancel_career_delete",

            use_container_width=True
        ):

            st.session_state.pop(
                "career_delete_target",
                None
            )

            st.rerun()

    with right:

        if st.button(

            "Delete report",

            key="confirm_career_delete",

            type="primary",

            use_container_width=True
        ):

            user = st.session_state.get("user")

            if (
                not user
                or user["user_id"] != user_id
            ):

                st.error("Authentication required.")

                return

            response = remove_career_report(
                user_id,
                record["report_id"]
            )

            if response["success"]:

                st.session_state.pop(
                    "career_delete_target",
                    None
                )

                st.session_state[
                    "career_history_message"
                ] = response["message"]

                st.rerun()

            else:

                st.error(response["message"])


# Render assessment score history
def render_assessment_history(user_id):

    response = fetch_career_score_history(
        user_id
    )

    if not response["success"]:

        st.warning(response["message"])

        return

    records = response["records"]

    if not records:

        st.info(
            "Save career assessments to "
            "view your preparation history."
        )

        return

    assessment_type = st.selectbox(

        "Assessment type",

        options=[
            "reality_check",
            "job_readiness"
        ],

        format_func=lambda value: REPORT_LABELS[value],

        key="career_history_assessment_type"
    )

    filtered = [

        record

        for record in records

        if record["report_type"] == assessment_type
    ]

    roles = sorted({

        record["target_role"] or "Target not specified"

        for record in filtered
    })

    if not roles:

        st.info("No saved assessments for this type.")

        return

    selected_role = st.selectbox(

        "Target role",

        options=roles,

        key="career_history_target_role"
    )

    filtered = [

        record

        for record in filtered

        if (
            record["target_role"]
            or "Target not specified"
        ) == selected_role
    ]

    rows = [

        {
            "Assessment": index,

            "Score": float(record["score"]),

            "Evaluation": record["evaluation_type"],

            "Date": record["created_at"].strftime(
                "%d %b %Y, %H:%M"
            )
        }

        for index, record in enumerate(
            filtered,
            start=1
        )
    ]

    st.subheader("Saved preparation assessments")

    st.line_chart(
        rows,
        x="Assessment",
        y="Score"
    )

    st.dataframe(

        rows,

        hide_index=True,

        use_container_width=True
    )

    st.caption(
        "Historical scores are most useful when "
        "the target requirements and evaluation "
        "method remain comparable. Changes may "
        "also reflect different self-assessment "
        "responses."
    )


# Main Career History workspace
def render_career_history():

    user = st.session_state.get("user")

    if not user:

        return

    user_id = user["user_id"]

    selected = st.session_state.get(
        "selected_career_report"
    )

    if selected is not None:

        render_saved_career_report(
            user_id,
            selected
        )

        return

    render_career_history_statistics(
        user_id
    )

    message = st.session_state.pop(
        "career_history_message",
        None
    )

    if message:

        st.success(message)

    view = st.radio(

        "Career history view",

        options=[
            "Saved reports",
            "Preparation history"
        ],

        horizontal=True,

        label_visibility="collapsed",

        key="career_history_view"
    )

    if view == "Preparation history":

        render_assessment_history(user_id)

        return

    response = fetch_career_history(
        user_id
    )

    if not response["success"]:

        st.error(response["message"])

        return

    records = response["records"]

    if not records:

        st.info(
            "Your saved career reports "
            "will appear here."
        )

        return

    search = st.text_input(

        "Search career reports",

        placeholder="Search report title or target role...",

        key="career_history_search"

    ).strip().casefold()

    selected_type = st.selectbox(

        "Filter report type",

        options=[
            "all",
            *REPORT_LABELS.keys()
        ],

        format_func=lambda value: (
            "All career reports"
            if value == "all"
            else REPORT_LABELS[value]
        ),

        key="career_history_filter"
    )

    filtered = [

        record

        for record in records

        if (

            selected_type == "all"

            or record["report_type"] == selected_type

        )

        and (

            search in record["title"].casefold()

            or search in (
                record["target_role"] or ""
            ).casefold()
        )
    ]

    st.caption(
        f"{len(filtered)} career report(s)"
    )

    if not filtered:

        st.info("No reports match your search or filters.")

    for record in filtered:

        render_career_history_card(record)

    target = st.session_state.get(
        "career_delete_target"
    )

    if target is not None:

        record = next(

            (
                item
                for item in records
                if item["report_id"] == target
            ),

            None
        )

        if record:

            render_career_delete_dialog(
                user_id,
                record
            )

        else:

            st.session_state.pop(
                "career_delete_target",
                None
            )