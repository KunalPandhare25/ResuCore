from html import escape

import streamlit as st

from components.navigation import navigate_to

from services.interview_history_service import (
    save_interview,
    fetch_interview_history,
    fetch_saved_interview,
    remove_interview
)

from services.interview_progress_service import (
    build_interview_history_statistics,
    build_interview_progress
)

from components.interview_performance_ui import (
    render_performance_metrics,
    render_dimension_analysis,
    render_category_analysis,
    render_performance_insights,
    render_learning_priorities,
    render_local_recommendations,
    render_improvement_plan
)


# Escape dynamic HTML
def safe(value):

    return escape(str(value))


# Format score
def format_score(value):

    if value is None:
        return "—"

    return f"{float(value):g}%"


# Format score change
def format_change(value):

    if value is None:
        return "—"

    return f"{value:+g} pp"


# Format saved interview date
def format_date(value):

    if hasattr(value, "strftime"):

        return value.strftime(
            "%d %b %Y, %I:%M %p"
        ) + " UTC"

    return str(value)


# Open interview history
def open_interview_history():

    st.session_state["profile_workspace_section"] = (
        "Interview history"
    )

    navigate_to("profile")


# Save completed interview panel
def render_save_interview(user_id, session):

    scope = session["session_id"]

    with st.container(key="interview_save_panel"):

        st.html("""
            <div class="rc-ih-save-heading">

                <h3>Keep track of your progress</h3>

                <p>
                    Save this interview to revisit your
                    answers, evaluations and improvement plan.
                </p>

            </div>
        """)

        consent = st.checkbox(

            "Save my interview questions, submitted "
            "answers, evaluations and improvement plan "
            "to my account history.",

            key=f"save_interview_consent_{scope}"
        )

        left, right = st.columns(2)

        with left:

            submitted = st.button(

                "Save interview",

                type="primary",

                disabled=not consent,

                use_container_width=True,

                key=f"save_interview_{scope}"
            )

        with right:

            st.button(

                "View interview history",

                use_container_width=True,

                key=f"view_interview_history_{scope}",

                on_click=open_interview_history
            )

        if submitted:

            user = st.session_state.get("user")

            if not user or user["user_id"] != user_id:

                st.error(
                    "Authentication required."
                )

                return

            response = save_interview(

                user_id,

                session,

                consent=consent
            )

            if response["success"]:

                st.success(
                    response["message"]
                )

            else:

                st.error(
                    response["message"]
                )


# Render interview history header
def render_history_header():

    st.html("""
        <div class="rc-ih-hero">

            <div>

                <h2>Interview history</h2>

                <p>
                    Review your previous attempts
                    and track your interview preparation.
                </p>

            </div>

        </div>
    """)


# Render history statistics
def render_history_metrics(records):

    stats = build_interview_history_statistics(
        records
    )

    metrics = [

        (
            "Saved interviews",
            stats["total_interviews"]
        ),

        (
            "Completed interviews",
            stats["completed_interviews"]
        ),

        (
            "Fully evaluated",
            stats["fully_evaluated_interviews"]
        ),

        (
            "Evaluated answers",
            stats["evaluated_answers"]
        )
    ]

    cards = ""

    for label, value in metrics:

        cards += f"""
            <div class="rc-ih-metric">

                <span>{safe(label)}</span>

                <strong>{value}</strong>

            </div>
        """

    st.html(f"""
        <div class="rc-ih-metric-grid">
            {cards}
        </div>
    """)


# Render progress intelligence
def render_progress_tracking(
    records,
    reference
):

    progress = build_interview_progress(

        records,

        reference
    )

    st.html(f"""
        <div class="rc-ih-section-heading">

            <h3>Performance progress</h3>

            <p>
                {safe(reference["target_role"])}
                · {safe(reference["interview_type"])}
                · {safe(reference["difficulty"])}
                · {reference["question_count"]} questions
            </p>

        </div>
    """)

    if progress["total_attempts"] == 0:

        st.info(

            "Complete and evaluate every question "
            "in an interview to unlock progress tracking."
        )

        return

    metrics = [

        (
            "Latest score",

            format_score(
                progress["latest_score"]
            )
        ),

        (
            "Best score",

            format_score(
                progress["best_score"]
            )
        ),

        (
            "Recent change",

            format_change(
                progress["recent_change"]
            )
        ),

        (
            "Overall change",

            format_change(
                progress["overall_change"]
            )
        )
    ]

    cards = ""

    for label, value in metrics:

        cards += f"""
            <div class="rc-ih-metric">

                <span>{safe(label)}</span>

                <strong>{safe(value)}</strong>

            </div>
        """

    st.html(f"""
        <div class="rc-ih-metric-grid">
            {cards}
        </div>
    """)

    bars = ""

    for item in progress["attempts"]:

        score = item["score"]

        width = max(
            0,
            min(100, score)
        )

        bars += f"""
            <div class="rc-ih-chart-row">

                <div class="rc-ih-chart-label">

                    <strong>
                        Attempt {item["attempt_number"]}
                    </strong>

                    <small>
                        {safe(format_date(item["date"]))}
                    </small>

                </div>

                <div class="rc-ih-chart-track">

                    <div
                        class="rc-ih-chart-fill"
                        style="width:{width}%"
                    ></div>

                </div>

                <strong class="rc-ih-chart-score">
                    {score:g}%
                </strong>

            </div>
        """

    st.html(f"""
        <div class="rc-ih-chart-panel">

            <h3>Score history</h3>

            {bars}

        </div>
    """)

    if progress["total_attempts"] < 2:

        st.caption(

            "Complete another comparable interview "
            "to measure your progress."
        )

    st.caption(

        "Only fully evaluated interviews with matching "
        "configurations are compared. Questions and AI "
        "evaluations can still differ between attempts."
    )


# Render saved interview summary card
def render_interview_card(record):

    role = safe(record["target_role"])

    interview_type = safe(
        record["interview_type"]
    )

    difficulty = safe(
        record["difficulty"]
    )

    status = safe(
        record["status"].title()
    )

    date = safe(
        format_date(record["completed_at"])
    )

    score = format_score(
        record["average_score"]
    )

    st.html(f"""
        <div class="rc-ih-history-card">

            <div class="rc-ih-history-main">

                <div class="rc-ih-history-icon">
                    ☷
                </div>

                <div>

                    <h3>{role}</h3>

                    <p>
                        {interview_type} · {difficulty}
                    </p>

                    <small>{date}</small>

                </div>

            </div>

            <div class="rc-ih-history-details">

                <span>{status}</span>

                <span>
                    {record["evaluated_count"]}/
                    {record["question_count"]} evaluated
                </span>

            </div>

            <div class="rc-ih-history-score">

                <strong>{score}</strong>

                <small>Average score</small>

            </div>

        </div>
    """)


# Render saved interview answers
def render_saved_answers(snapshot):

    st.subheader("Saved interview answers")

    questions = {

        item["question_number"]: item

        for item in snapshot["questions"]
    }

    for record in snapshot["answers"]:

        number = record["question_number"]

        question = questions[number]

        label = (

            f"Question {number} · "

            f'{record["status"].title()}'
        )

        with st.expander(label):

            st.markdown("**Interview question**")

            st.text(question["question"])

            if record["status"] == "skipped":

                st.info(
                    "This question was skipped."
                )

                continue

            st.markdown("**Your answer**")

            st.text(record["answer"])

            evaluation = record.get(
                "evaluation"
            )

            if evaluation is None:

                st.caption(
                    "This answer was not evaluated."
                )

                continue

            st.divider()

            st.metric(

                "Answer score",

                format_score(
                    evaluation["overall_score"]
                )
            )

            st.text(
                evaluation["assessment"]
            )

            for dimension, score in evaluation[
                "scores"
            ].items():

                st.write(

                    f"{dimension.title()} — {score}/10"
                )

                st.progress(score / 10)

            sections = [

                ("Strengths", "strengths"),

                ("Improvements", "improvements"),

                ("Missing topics", "missing_topics"),

                (
                    "Learning recommendations",

                    "learning_recommendations"
                )
            ]

            for title, field in sections:

                if evaluation.get(field):

                    st.markdown(f"**{title}**")

                    for item in evaluation[field]:

                        st.text(f"• {item}")

            st.markdown("**Example improved answer**")

            st.info(
                evaluation["improved_answer"]
            )


# Close interview details
def close_saved_interview():

    st.session_state.pop(

        "selected_interview_history",

        None
    )


# Display a saved interview
def render_saved_interview(
    user_id,
    history_id
):

    st.button(

        "← Back to interview history",

        key="back_interview_history",

        on_click=close_saved_interview
    )

    response = fetch_saved_interview(

        user_id,

        history_id
    )

    if not response["success"]:

        st.error(
            response["message"]
        )

        return

    record = response["record"]

    snapshot = record["snapshot_json"]

    render_interview_card(record)

    report = snapshot["performance"]

    # Reuse performance dashboard components
    with st.container(
        key="interview_performance"
    ):

        render_performance_metrics(report)

        if report["evaluated"] > 0:

            render_dimension_analysis(report)

            render_category_analysis(report)

            render_performance_insights(report)

            render_learning_priorities(report)

            render_local_recommendations(report)

            st.caption(report["disclaimer"])

        plan = snapshot.get(
            "improvement_plan"
        )

        if plan:

            render_improvement_plan(

                plan["data"],

                plan["daily_minutes"]
            )

    render_saved_answers(snapshot)

    st.divider()

    # Delete confirmation
    with st.expander("Delete saved interview"):

        st.warning(

            "This permanently removes the saved "
            "interview, answers, evaluations and "
            "improvement plan from your account."
        )

        confirmed = st.checkbox(

            "I understand and want to delete this interview.",

            key=f"confirm_delete_interview_{history_id}"
        )

        if st.button(

            "Permanently delete interview",

            disabled=not confirmed,

            key=f"delete_interview_{history_id}"
        ):

            result = remove_interview(

                user_id,

                history_id
            )

            if result["success"]:

                close_saved_interview()

                st.session_state[
                    "interview_history_message"
                ] = result["message"]

                st.rerun()

            else:

                st.error(
                    result["message"]
                )


# Main interview history component
def render_interview_history():

    user = st.session_state.get("user")

    if not user:
        st.stop()

    user_id = user["user_id"]

    with st.container(
        key="interview_history"
    ):

        message = st.session_state.pop(

            "interview_history_message",

            None
        )

        if message:

            st.success(message)

        selected = st.session_state.get(
            "selected_interview_history"
        )

        if selected is not None:

            render_saved_interview(

                user_id,

                selected
            )

            return

        render_history_header()

        response = fetch_interview_history(
            user_id
        )

        if not response["success"]:

            st.error(
                response["message"]
            )

            return

        records = response["records"]

        if not records:

            st.html("""
                <div class="rc-ih-empty">

                    <div class="rc-ih-empty-icon">
                        ☷
                    </div>

                    <h3>No saved interviews yet</h3>

                    <p>
                        Complete and save your first
                        mock interview to begin tracking
                        your performance.
                    </p>

                </div>
            """)

            st.button(

                "Start mock interview",

                type="primary",

                key="history_start_interview",

                on_click=navigate_to,

                args=("mock_interview",)
            )

            return

        render_history_metrics(records)

        references = {

            record["history_id"]: record

            for record in records
        }

        selected_reference = st.selectbox(

            "Compare performance for",

            options=list(references),

            format_func=lambda value: (

                f'{references[value]["target_role"]} · '

                f'{references[value]["interview_type"]} · '

                f'{references[value]["difficulty"]} · '

                f'{references[value]["question_count"]} questions'
            ),

            key="interview_progress_reference"
        )

        render_progress_tracking(

            records,

            references[selected_reference]
        )

        st.subheader("Previous interviews")

        search = st.text_input(

            "Search interviews",

            placeholder="Search by target role...",

            key="interview_history_search"
        ).strip().casefold()

        filtered = [

            record

            for record in records

            if search in record[
                "target_role"
            ].casefold()
        ]

        st.caption(
            f"{len(filtered)} saved interviews found."
        )

        if not filtered:

            st.info(
                "No matching interviews found."
            )

        for record in filtered:

            history_id = record["history_id"]

            with st.container(

                key=f"interview_history_card_{history_id}"
            ):

                render_interview_card(record)

                if st.button(

                    "View interview report ↗",

                    use_container_width=True,

                    key=f"view_saved_interview_{history_id}"
                ):

                    st.session_state[
                        "selected_interview_history"
                    ] = history_id

                    st.rerun()