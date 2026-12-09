
from html import escape

import streamlit as st

from components.navigation import navigate_to

from components.match_results_ui import (
    render_match_results
)

from services.match_history_service import (
    fetch_match_history,
    fetch_match,
    remove_match,
    fetch_match_statistics
)


# Format nullable matching score
def format_match_score(score):

    if score is None:
        return "N/A"

    return f"{float(score):g}%"


# Format saved timestamp
def format_match_date(value):

    if hasattr(value, "strftime"):

        return value.strftime(
            "%d %b %Y"
        )

    return str(value or "")


# Select comparison
def select_saved_match(match_id):

    st.session_state[
        "selected_job_match"
    ] = match_id


# Close saved comparison
def close_saved_match():

    st.session_state.pop(
        "selected_job_match",
        None
    )


# Cancel deletion
def cancel_match_delete():

    st.session_state.pop(
        "job_match_delete_target",
        None
    )


# Request comparison deletion
def request_match_delete(match_id):

    st.session_state[
        "job_match_delete_target"
    ] = match_id


# Render saved matching statistics
def render_match_history_statistics(user_id):

    response = fetch_match_statistics(
        user_id
    )

    if not response["success"]:

        st.warning(
            response["message"]
        )

        return

    statistics = response["statistics"]

    with st.container(
        key="match_history_metrics"
    ):

        first, second, third = st.columns(3)

        with first:

            st.metric(
                "Saved comparisons",
                statistics["total_matches"]
            )

        with second:

            st.metric(
                "Best full score",
                format_match_score(
                    statistics["best_full_score"]
                )
            )

        with third:

            st.metric(
                "Full evaluations",
                statistics["full_matches"]
            )


# Render empty match history
def render_empty_match_history():

    st.html("""
        <div class="rc-match-history-empty">

            <div class="rc-match-history-title">
                Your opportunities start here.
            </div>

            <p>
                Compare a resume against a job
                description and save the results
                to build your opportunity history.
            </p>

        </div>
    """)

    st.button(
        "Open Job Matcher",
        key="history_open_job_matcher",
        type="primary",
        on_click=navigate_to,
        args=("job_matcher",)
    )


# Render a saved match card
def render_saved_match_card(record):

    match_id = record["match_id"]

    score = format_match_score(
        record["compatibility_score"]
    )

    evaluation = record[
        "evaluation_type"
    ].title()

    date = format_match_date(
        record["updated_at"]
    )

    with st.container(
        key=f"saved_match_card_{match_id}"
    ):

        st.html(f"""
            <div class="rc-match-history-card">

                <div class="rc-match-history-top">

                    <div class="rc-match-history-info">

                        <strong>
                            {escape(record["job_title"])}
                        </strong>

                        <span>
                            {escape(record["company"])}
                        </span>

                    </div>

                    <div class="rc-match-history-score">

                        <strong>{score}</strong>

                        <small>
                            {escape(evaluation)} evaluation
                        </small>

                    </div>

                </div>

                <div class="rc-match-history-meta">

                    Resume:
                    {escape(record["file_name"])}

                </div>

                <div class="rc-match-history-meta">
                    Updated {escape(date)}
                </div>

            </div>
        """)

        left, right = st.columns([3, 1])

        with left:

            st.button(
                "View comparison",
                key=f"view_match_{match_id}",
                type="primary",
                use_container_width=True,
                on_click=select_saved_match,
                args=(match_id,)
            )

        with right:

            st.button(
                "Delete",
                key=f"delete_match_{match_id}",
                use_container_width=True,
                on_click=request_match_delete,
                args=(match_id,)
            )


# Confirm job comparison deletion
@st.dialog(
    "Delete comparison?",
    dismissible=False
)
def render_match_delete_dialog(user_id, record):

    st.html(f"""
        <div class="rc-delete-content">

            <div class="rc-delete-description">
                Are you sure you want to remove
                this saved job comparison?
            </div>

            <div class="rc-delete-file">

                <div class="rc-delete-file-info">

                    <div class="rc-delete-file-name">
                        {escape(record["job_title"])}
                    </div>

                    <div class="rc-delete-file-caption">
                        {escape(record["company"])}
                    </div>

                </div>

            </div>

            <div class="rc-delete-warning">
                This action cannot be undone.
            </div>

        </div>
    """)

    with st.container(
        key="job_match_delete_actions"
    ):

        left, right = st.columns(2)

        with left:

            cancelled = st.button(
                "Cancel",
                key="cancel_match_delete",
                use_container_width=True
            )

        with right:

            confirmed = st.button(
                "Delete comparison",
                key="confirm_match_delete",
                type="primary",
                use_container_width=True
            )

    if cancelled:

        cancel_match_delete()

        st.rerun()

    if confirmed:

        user = st.session_state.get(
            "user"
        )

        if (
            not user
            or user["user_id"] != user_id
        ):

            cancel_match_delete()

            st.rerun()

        response = remove_match(
            user_id,
            record["match_id"]
        )

        if response["success"]:

            cancel_match_delete()

            close_saved_match()

            st.session_state[
                "match_history_message"
            ] = response["message"]

            st.rerun()

        else:

            st.error(
                response["message"]
            )


# Render individual saved comparison
def render_saved_match(user_id, match_id):

    st.button(
        "← Back to job match history",
        key="back_to_match_history",
        on_click=close_saved_match
    )

    response = fetch_match(
        user_id,
        match_id
    )

    if not response["success"]:

        st.error(
            response["message"]
        )

        return

    record = response["record"]

    st.caption(
        f'Saved comparison · {record["file_name"]}'
    )

    render_match_results(
        record["match_json"],
        key_prefix=f"saved_match_{match_id}"
    )


# Main job match history
def render_match_history():

    user = st.session_state.get(
        "user"
    )

    if not user:
        return

    user_id = user["user_id"]

    selected = st.session_state.get(
        "selected_job_match"
    )

    if selected is not None:

        render_saved_match(
            user_id,
            selected
        )

        return

    st.subheader("Job match history")

    st.caption(
        "Revisit your saved job comparisons "
        "and track your opportunities."
    )

    message = st.session_state.pop(
        "match_history_message",
        None
    )

    if message:
        st.success(message)

    render_match_history_statistics(
        user_id
    )

    response = fetch_match_history(
        user_id
    )

    if not response["success"]:

        st.error(
            response["message"]
        )

        return

    records = response["records"]

    if not records:

        render_empty_match_history()

        return

    search = st.text_input(
        "Search saved comparisons",
        placeholder=(
            "Search by job title, company "
            "or resume filename..."
        ),
        key="match_history_search"
    ).strip().casefold()

    filtered = [

        record

        for record in records

        if not search or any(
            search in str(
                record.get(field, "")
            ).casefold()

            for field in [
                "job_title",
                "company",
                "file_name"
            ]
        )
    ]

    st.caption(
        f"{len(filtered)} comparison(s) found"
    )

    if not filtered:

        st.info(
            "No matching comparisons found."
        )

    for record in filtered:

        render_saved_match_card(
            record
        )

    target = st.session_state.get(
        "job_match_delete_target"
    )

    if target is not None:

        record = next(
            (
                item for item in records
                if item["match_id"] == target
            ),
            None
        )

        if record is not None:

            render_match_delete_dialog(
                user_id,
                record
            )

        else:

            cancel_match_delete()
