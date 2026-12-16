import json
import time
import hashlib

from html import escape

import streamlit as st

from services.interview_performance_service import (
    build_interview_performance
)

from services.ai_interview_improvement_service import (
    STUDY_MINUTES,
    prepare_improvement_payload,
    generate_interview_improvement
)

from services.ai_usage_service import execute_managed_ai

from utils.ai_config import AIConfig


# Escape dynamic HTML content
def safe(value):

    return escape(str(value))


# Format performance scores
def format_score(value):

    if value is None:
        return "—"

    return f"{value:g}%"


# Generate reusable progress bar
def progress_bar(value):

    if value is None:
        return ""

    width = max(0, min(100, float(value)))

    return f"""
        <div class="rc-ip-track">
            <div
                class="rc-ip-fill"
                style="width:{width}%"
            ></div>
        </div>
    """


# Render performance overview
def render_performance_metrics(report):

    metrics = [

        (
            "Average score",
            format_score(report["average_score"]),
            "Evaluated answers"
        ),

        (
            "Highest score",
            format_score(report["highest_score"]),
            "Best evaluated answer"
        ),

        (
            "Lowest score",
            format_score(report["lowest_score"]),
            "Lowest evaluated answer"
        ),

        (
            "Evaluation coverage",
            format_score(report["evaluation_coverage"]),
            f'{report["evaluated"]} of '
            f'{report["total_questions"]} questions'
        )
    ]

    cards = ""

    for label, value, description in metrics:

        cards += f"""
            <div class="rc-ip-metric">

                <div class="rc-ip-metric-label">
                    {safe(label)}
                </div>

                <div class="rc-ip-metric-value">
                    {safe(value)}
                </div>

                <div class="rc-ip-metric-caption">
                    {safe(description)}
                </div>

            </div>
        """

    st.html(f"""
        <div class="rc-ip-hero">

            <div class="rc-ip-hero-content">

                <div class="rc-ip-hero-context">
                    Interview report
                </div>

                <h2>
                    {safe(report["target_role"])}
                </h2>

                <p>
                    {safe(report["interview_type"])}
                    · {safe(report["difficulty"])}
                </p>

            </div>

            <div class="rc-ip-hero-score">

                <strong>
                    {format_score(report["average_score"])}
                </strong>

                <span>Average evaluated score</span>

            </div>

        </div>

        <div class="rc-ip-metric-grid">
            {cards}
        </div>

        <div class="rc-ip-coverage">

            <div class="rc-ip-row">

                <span>Evaluation progress</span>

                <strong>
                    {report["evaluated"]} /
                    {report["total_questions"]}
                </strong>

            </div>

            {progress_bar(report["evaluation_coverage"])}

        </div>
    """)

    if report["evaluation_coverage"] < 100:

        st.caption(

            "Scores reflect evaluated answers only, "
            "not the entire interview."
        )


# Render evaluation dimensions
def render_dimension_analysis(report):

    rows = ""

    labels = {

        "relevance": "Answer relevance",

        "accuracy": "Accuracy and soundness",

        "completeness": "Answer completeness",

        "clarity": "Written clarity"
    }

    for item in report["dimensions"]:

        value = item["percentage"]

        if value is None:
            continue

        label = labels.get(
            item["dimension"],
            item["dimension"].title()
        )

        rows += f"""
            <div class="rc-ip-dimension">

                <div class="rc-ip-row">

                    <span>{safe(label)}</span>

                    <strong>{format_score(value)}</strong>

                </div>

                {progress_bar(value)}

            </div>
        """

    st.html(f"""
        <section class="rc-ip-panel">

            <h3>Performance breakdown</h3>

            <p class="rc-ip-muted">
                Understand how your written answers
                performed across four dimensions.
            </p>

            {rows}

        </section>
    """)


# Render question category analysis
def render_category_analysis(report):

    cards = ""

    for item in report["categories"]:

        cards += f"""
            <div class="rc-ip-category">

                <div class="rc-ip-row">

                    <strong>
                        {safe(item["category"].title())}
                    </strong>

                    <strong>
                        {format_score(item["average_score"])}
                    </strong>

                </div>

                {progress_bar(item["average_score"])}

                <div class="rc-ip-category-caption">

                    {item["answered"]} answered ·
                    {item["evaluated"]} evaluated ·
                    {item["total_questions"]} questions

                </div>

            </div>
        """

    st.html(f"""
        <section class="rc-ip-panel">

            <h3>Category performance</h3>

            <div class="rc-ip-category-grid">
                {cards}
            </div>

        </section>
    """)


# Render strengths and development areas
def render_performance_insights(report):

    strengths = ""

    developments = ""

    for item in report["strengths"]:

        strengths += f"""
            <div class="rc-ip-insight-item">

                <span>
                    {safe(item["dimension"].title())}
                </span>

                <strong>
                    {format_score(item["percentage"])}
                </strong>

            </div>
        """

    for item in report["development_areas"]:

        developments += f"""
            <div class="rc-ip-insight-item">

                <span>
                    {safe(item["dimension"].title())}
                </span>

                <strong>
                    {format_score(item["percentage"])}
                </strong>

            </div>
        """

    if not strengths:

        strengths = """
            <p class="rc-ip-muted">
                No dimensions have reached the
                strength threshold yet.
            </p>
        """

    if not developments:

        developments = """
            <p class="rc-ip-muted">
                No evaluated dimensions are below
                the development threshold.
            </p>
        """

    st.html(f"""
        <div class="rc-ip-insight-grid">

            <section class="rc-ip-insight rc-ip-strength">

                <div class="rc-ip-insight-icon">✓</div>

                <h3>Your strengths</h3>

                {strengths}

            </section>

            <section class="rc-ip-insight rc-ip-development">

                <div class="rc-ip-insight-icon">↗</div>

                <h3>Areas to develop</h3>

                {developments}

            </section>

        </div>
    """)


# Render HTML text lists
def render_text_list(items):

    return "".join(

        f"<li>{safe(item)}</li>"

        for item in items
    )


# Render learning priorities
def render_learning_priorities(report):

    priorities = report["learning_priorities"]

    if not priorities:

        st.html("""
            <section class="rc-ip-panel">

                <h3>Learning priorities</h3>

                <p class="rc-ip-muted">
                    No specific learning gaps were
                    identified in the evaluated answers.
                </p>

            </section>
        """)

        return

    cards = ""

    for item in priorities:

        topics = render_text_list(
            item["missing_topics"]
        )

        improvements = render_text_list(
            item["improvements"]
        )

        topic_section = (

            f"""
            <h4>Topics to review</h4>
            <ul>{topics}</ul>
            """

            if topics else ""
        )

        improvement_section = (

            f"""
            <h4>How to improve</h4>
            <ul>{improvements}</ul>
            """

            if improvements else ""
        )

        cards += f"""
            <details class="rc-ip-priority">

                <summary>

                    <span>

                        <small>
                            {safe(item["category"].title())}
                            · Question {item["question_number"]}
                        </small>

                        <strong>
                            {safe(item["focus_area"])}
                        </strong>

                    </span>

                    <span class="rc-ip-priority-score">
                        {format_score(item["score"])}
                    </span>

                </summary>

                <div class="rc-ip-priority-body">

                    {topic_section}

                    {improvement_section}

                </div>

            </details>
        """

    st.html(f"""
        <section class="rc-ip-panel">

            <h3>Learning priorities</h3>

            <p class="rc-ip-muted">
                Review topics that need further practice.
            </p>

            <div class="rc-ip-priority-list">
                {cards}
            </div>

        </section>
    """)


# Render local recommendations
def render_local_recommendations(report):

    recommendations = render_text_list(
        report["recommendations"]
    )

    st.html(f"""
        <section class="rc-ip-panel">

            <h3>Recommended next steps</h3>

            <ul class="rc-ip-recommendations">
                {recommendations}
            </ul>

        </section>
    """)


# Render readable privacy information
def preview_html(value):

    if isinstance(value, dict):

        result = ""

        for key, item in value.items():

            label = key.replace("_", " ").capitalize()

            result += f"""
                <div class="rc-ip-preview-field">

                    <span class="rc-ip-preview-label">
                        {safe(label)}
                    </span>

                    {preview_html(item)}

                </div>
            """

        return result

    if isinstance(value, list):

        if not value:

            return '<span class="rc-ip-muted">None</span>'

        items = "".join(

            f"<li>{preview_html(item)}</li>"

            for item in value
        )

        return f"<ul>{items}</ul>"

    if value is None:

        return '<span class="rc-ip-muted">Not available</span>'

    return f"""
        <div class="rc-ip-preview-value">
            {safe(value)}
        </div>
    """


# Render AI improvement roadmap
def render_improvement_plan(plan, daily_minutes):

    days = ""

    for item in plan["daily_plan"]:

        open_attribute = "open" if item["day"] == 1 else ""

        days += f"""
            <details class="rc-ip-day" {open_attribute}>

                <summary>

                    <span class="rc-ip-day-number">
                        {item["day"]:02d}
                    </span>

                    <span class="rc-ip-day-title">

                        <small>Day {item["day"]}</small>

                        <strong>
                            {safe(item["focus"])}
                        </strong>

                    </span>

                </summary>

                <div class="rc-ip-day-body">

                    <h4>Study task</h4>

                    <p>{safe(item["study_task"])}</p>

                    <h4>Practice question</h4>

                    <p>{safe(item["practice_question"])}</p>

                    <div class="rc-ip-checkpoint">

                        <h4>Daily checkpoint</h4>

                        <p>{safe(item["checkpoint"])}</p>

                    </div>

                </div>

            </details>
        """

    sections = [

        ("Learning priorities", "learning_priorities"),

        ("Answering strategies", "answering_strategies"),

        ("Success indicators", "success_indicators"),

        ("Review notes", "review_notes")
    ]

    insight_cards = ""

    for title, field in sections:

        if plan[field]:

            insight_cards += f"""
                <div class="rc-ip-plan-card">

                    <h3>{safe(title)}</h3>

                    <ul>
                        {render_text_list(plan[field])}
                    </ul>

                </div>
            """

    st.html(f"""
        <div class="rc-ip-plan-intro">

            <h2>Your seven-day improvement plan</h2>

            <div class="rc-ip-plan-duration">

                {daily_minutes} minutes per day ·
                {daily_minutes * 7} minutes total

            </div>

            <p>{safe(plan["overview"])}</p>

        </div>

        <div class="rc-ip-roadmap">
            {days}
        </div>

        <div class="rc-ip-plan-grid">
            {insight_cards}
        </div>
    """)


# Generate personalized improvement strategy
def render_improvement_generation(
    user_id,
    session,
    report
):

    scope = session["session_id"]

    with st.container(key="interview_improvement_panel"):

        st.html("""
            <div class="rc-ip-generation-heading">

                <h2>Build your improvement plan</h2>

                <p>
                    Turn your interview feedback into
                    a practical seven-day preparation strategy.
                </p>

            </div>
        """)

        daily_minutes = st.selectbox(

            "Available study time per day",

            options=STUDY_MINUTES,

            index=1,

            format_func=lambda value: f"{value} minutes",

            key=f"interview_study_time_{scope}"
        )

        payload = prepare_improvement_payload(

            report,

            daily_minutes
        )

        fingerprint = hashlib.sha256(

            json.dumps(

                payload,

                sort_keys=True,

                ensure_ascii=False

            ).encode("utf-8")

        ).hexdigest()

        request_scope = f"{scope}_{fingerprint[:16]}"

        stored = session.get("improvement_plan")

        if stored and stored["fingerprint"] != fingerprint:

            session.pop("improvement_plan", None)

            stored = None

        with st.expander(
            "Review information shared with Gemini"
        ):

            st.caption(

                "Review the performance summary and "
                "learning priorities before sending "
                "them to Gemini. Original submitted "
                "answers are not sent."
            )

            st.html(f"""
                <div class="rc-ip-preview">
                    {preview_html(payload)}
                </div>
            """)

        consent = st.checkbox(

            "I agree to share these performance details "
            "with Gemini.",

            key=f"improvement_consent_{request_scope}"
        )

        if st.button(

            "Generate my improvement plan ↗",

            type="primary",

            use_container_width=True,

            disabled=not consent or stored is not None,

            key=f"generate_improvement_{request_scope}"
        ):

            user = st.session_state.get("user")

            if not user or user["user_id"] != user_id:

                st.error("Authentication required.")

                return

            cooldown_key = f"ai_last_request_{user_id}"

            now = time.time()

            last_request = st.session_state.get(
                cooldown_key,
                0
            )

            if (
                now - last_request
                < AIConfig.REQUEST_COOLDOWN
            ):

                st.warning(

                    "Please wait before making "
                    "another AI request."
                )

                return

            st.session_state[cooldown_key] = now

            with st.spinner(
                "Creating your personalized improvement plan..."
            ):

                response = execute_managed_ai(

                    user_id,

                    "interview_improvement",

                    lambda: generate_interview_improvement(

                        payload,

                        consent=consent
                    ),

                    consent=consent
                )

            if response["success"]:

                session["improvement_plan"] = {

                    "fingerprint": fingerprint,

                    "response": response
                }

                st.rerun()

            else:

                st.error(response["message"])

    if stored:

        render_improvement_plan(

            stored["response"]["data"],

            daily_minutes
        )


# Main performance intelligence component
def render_interview_performance(
    user_id,
    session
):

    report = build_interview_performance(
        session
    )

    with st.container(key="interview_performance"):

        st.html("""
            <div class="rc-ip-section-heading">

                <h2>Interview performance</h2>

                <p>
                    Understand your performance and
                    prepare for your next interview.
                </p>

            </div>
        """)

        render_performance_metrics(report)

        if report["evaluated"] == 0:

            st.info(

                "Evaluate at least one submitted answer "
                "to unlock your performance report."
            )

            return

        render_dimension_analysis(report)

        render_category_analysis(report)

        render_performance_insights(report)

        render_learning_priorities(report)

        render_local_recommendations(report)

        st.caption(report["disclaimer"])

        render_improvement_generation(

            user_id,

            session,

            report
        )