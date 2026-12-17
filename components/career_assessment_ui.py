import hashlib
import json
import time

from html import escape

import streamlit as st

from components.navigation import navigate_to

from services.match_history_service import (
    fetch_match_history,
    fetch_match
)

from services.career_gap_service import (
    analyze_career_gaps
)

from services.reality_check_service import (
    ASSESSMENT_LABELS
)

from services.ai_assessment_service import (
    prepare_assessment_payload,
    generate_assessment_guidance
)

from services.ai_usage_service import (
    execute_managed_ai
)

from utils.ai_config import (
    AIConfig,
    validate_ai_config
)

from components.career_history_ui import (
    render_save_career_report
)

DIMENSION_LABELS = {
    "skill_alignment": "Recognized skill alignment",
    "technical_understanding": "Technical understanding",
    "project_preparation": "Project preparation",
    "project_evidence": "Practical project evidence",
    "interview_preparation": "Interview preparation",
    "learning_consistency": "Learning consistency",
    "application_preparation": "Application preparation"
}


# Render assessment workspace header
def render_assessment_header(
    eyebrow,
    title,
    description
):

    st.html(f"""
        <div class="rc-ca-hero">

            <div class="rc-ca-decoration"></div>

            <div class="rc-ca-eyebrow">
                {escape(eyebrow)}
            </div>

            <div class="rc-ca-hero-title">
                {escape(title)}
            </div>

            <div class="rc-ca-hero-description">
                {escape(description)}
            </div>

        </div>
    """)


# Select an owned job comparison
def select_assessment_opportunity(
    user_id,
    scope
):

    response = fetch_match_history(user_id)

    if not response["success"]:

        st.error(response["message"])

        return None

    records = response["records"]

    if not records:

        st.info(
            "Save a job comparison before "
            "starting your career assessment."
        )

        st.button(
            "Open Job Matcher",
            key=f"{scope}_open_matcher",
            on_click=navigate_to,
            args=("job_matcher",),
            type="primary"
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
        "Select target opportunity",
        options=list(options),
        format_func=lambda value: options[value],
        key=f"{scope}_opportunity"
    )

    response = fetch_match(
        user_id,
        match_id
    )

    if not response["success"]:

        st.error(response["message"])

        return None

    record = response["record"]

    gap_result = analyze_career_gaps(
        record["match_json"]
    )

    if not gap_result["success"]:

        st.error(gap_result["message"])

        return None

    return {
        "record": record,
        "gap_result": gap_result
    }


# Render assessment rating
def render_assessment_question(
    label,
    question,
    key
):

    st.markdown(f"**{label}**")

    st.caption(question)

    return st.select_slider(
        label,
        options=list(ASSESSMENT_LABELS),
        value=2,
        format_func=lambda value: (
            f"{value} · {ASSESSMENT_LABELS[value]}"
        ),
        key=key,
        label_visibility="collapsed"
    )


# Format nullable percentage
def format_score(value):

    return (
        "N/A"
        if value is None
        else f"{value:g}%"
    )


# Build compact skill chips
def build_assessment_chips(
    values,
    variant="positive"
):

    if not values:

        return """
            <div class="rc-ca-empty">
                No indicators identified.
            </div>
        """

    variant = (
        "warning"
        if variant == "warning"
        else "positive"
    )

    return "".join(
        f"""
        <span class="rc-ca-chip rc-ca-{variant}">
            {escape(str(value))}
        </span>
        """
        for value in values
    )


# Render preparation score and breakdown
def render_assessment_summary(result):

    score = result["score"]

    progress = (
        score
        if score is not None
        else 0
    )

    rows = []

    for key, value in result["dimensions"].items():

        label = DIMENSION_LABELS.get(
            key,
            key.replace("_", " ").title()
        )

        width = (
            value
            if value is not None
            else 0
        )

        weight = result["weights"][key] * 100

        rows.append(f"""
            <div class="rc-ca-dimension">

                <div class="rc-ca-dimension-top">

                    <span>{escape(label)}</span>

                    <strong>{format_score(value)}</strong>

                </div>

                <div class="rc-ca-track">
                    <div style="width:{width}%"></div>
                </div>

                <small>
                    Base weight: {weight:g}%
                </small>

            </div>
        """)

    st.html(f"""
        <div class="rc-ca-summary">

            <div class="rc-ca-summary-top">

                <div class="rc-ca-summary-info">

                    <div class="rc-ca-label">
                        YOUR PREPARATION ASSESSMENT
                    </div>

                    <div class="rc-ca-role">
                        {escape(result["job_title"])}
                    </div>

                    <div class="rc-ca-company">
                        {escape(result["company"])}
                    </div>

                    <div class="rc-ca-rating">
                        {escape(result["rating"])}
                    </div>

                </div>

                <div class="rc-ca-ring"
                     style="--assessment-score:{progress}%">

                    <div class="rc-ca-ring-inner">

                        <strong>
                            {format_score(score)}
                        </strong>

                        <small>PREPARATION</small>

                    </div>

                </div>

            </div>

            <div class="rc-ca-divider"></div>

            <div class="rc-ca-dimensions">

                {''.join(rows)}

            </div>

            <div class="rc-ca-summary-footer">

                {escape(result["evaluation_type"].title())}
                evaluation · Recognized skills and
                self-reported preparation

            </div>

        </div>
    """)


# Render compact statistics
def render_assessment_metrics(metrics):

    cards = "".join(
        f"""
        <div class="rc-ca-metric">

            <div class="rc-ca-label">
                {escape(label)}
            </div>

            <div class="rc-ca-metric-value">
                {escape(str(value))}
            </div>

            <div class="rc-ca-metric-description">
                {escape(description)}
            </div>

        </div>
        """
        for label, value, description in metrics
    )

    st.html(
        '<div class="rc-ca-metrics">'
        + cards
        + "</div>"
    )


# Render recognized skill landscape
def render_assessment_skills(result):

    strengths = build_assessment_chips(
        result["matched_skills"]
    )

    gaps = build_assessment_chips(
        result["missing_skills"],
        "warning"
    )

    st.html(f"""
        <div class="rc-ca-grid">

            <div class="rc-ca-panel rc-ca-strength">

                <div class="rc-ca-panel-title">
                    ✓ Recognized matching skills
                </div>

                <div class="rc-ca-panel-caption">
                    Foundations identified in your resume
                </div>

                <div class="rc-ca-chips">
                    {strengths}
                </div>

            </div>

            <div class="rc-ca-panel rc-ca-development">

                <div class="rc-ca-panel-title">
                    ↗ Potential skill gaps
                </div>

                <div class="rc-ca-panel-caption">
                    Areas to review and develop
                </div>

                <div class="rc-ca-chips">
                    {gaps}
                </div>

            </div>

        </div>
    """)


# Render local assessment observations
def render_assessment_observations(result):

    cards = []

    if result["assessment_type"] == "reality_check":

        for item in result["observations"]:

            level = item["level"]

            cards.append(f"""
                <div class="rc-ca-observation">

                    <div class="rc-ca-observation-top">

                        <strong>
                            {escape(item["title"])}
                        </strong>

                        <span class="rc-ca-badge
                                     rc-ca-level-{escape(level)}">
                            {escape(level.title())}
                        </span>

                    </div>

                    <p>
                        {escape(item["description"])}
                    </p>

                </div>
            """)

    else:

        for item in result["priorities"]:

            label = DIMENSION_LABELS.get(
                item["dimension"],
                item["dimension"]
            )

            level = item["priority"]

            cards.append(f"""
                <div class="rc-ca-observation">

                    <div class="rc-ca-observation-top">

                        <strong>{escape(label)}</strong>

                        <span class="rc-ca-badge
                                     rc-ca-level-{escape(level)}">
                            {escape(level.title())}
                        </span>

                    </div>

                    <div class="rc-ca-priority-score">
                        {format_score(item["score"])}
                    </div>

                    <p>
                        {escape(item["recommendation"])}
                    </p>

                </div>
            """)

    st.html(
        '<div class="rc-ca-grid">'
        + "".join(cards)
        + "</div>"
    )


# Render complete deterministic assessment
def render_local_assessment(
    result,
    scope
):

    st.subheader(
        "Your preparation intelligence"
    )

    render_assessment_summary(result)

    if result["assessment_type"] == "reality_check":

        timeline = result["timeline"]

        metrics = [
            (
                "TARGET TIMELINE",
                f'{timeline["target_weeks"]} weeks',
                "Selected career development window"
            ),
            (
                "WEEKLY STUDY",
                f'{timeline["weekly_hours"]} hrs',
                "Available learning commitment"
            ),
            (
                "LEARNING BUDGET",
                f'{timeline["total_learning_hours"]} hrs',
                "Estimated total study time"
            )
        ]

    else:

        metrics = [
            (
                "MATCHING SKILLS",
                len(result["matched_skills"]),
                "Recognized job-related skills"
            ),
            (
                "POTENTIAL GAPS",
                len(result["missing_skills"]),
                "Skills requiring review"
            ),
            (
                "HIGH PRIORITIES",
                sum(
                    item["priority"] == "high"
                    for item in result["priorities"]
                ),
                "Preparation areas needing attention"
            )
        ]

    render_assessment_metrics(metrics)

    render_assessment_skills(result)

    st.subheader(
        "Your development priorities"
    )

    render_assessment_observations(result)

    st.caption(result["disclaimer"])

    st.download_button(
        "Download assessment report",
        data=json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        ),
        file_name=(
            f'resucore_{result["assessment_type"]}.json'
        ),
        mime="application/json",
        key=f"{scope}_local_download",
        use_container_width=True
    )


# Format candidate information without exposing raw Python lists
def assessment_preview_label(field):

    return escape(str(field).replace("_", " ").title())


# Render nested values safely
def build_preview_value(value, field=""):

    if value is None:
        return '<span class="rc-ap-muted">Not available (null)</span>'

    if isinstance(value, dict):

        if not value:
            return '<span class="rc-ap-muted">No information ({})</span>'

        rows = "".join(
            f'<div class="rc-ap-field">'
            f'<div class="rc-ap-field-label">{assessment_preview_label(name)}</div>'
            f'{build_preview_value(detail, str(name))}'
            f'</div>'
            for name, detail in value.items()
        )

        return f'<div class="rc-ap-record">{rows}</div>'

    if isinstance(value, list):

        if not value:
            return '<span class="rc-ap-muted">Not detected (empty list)</span>'

        # Short skill and section names use wrapping chips.
        chip_field = any(
            word in field.lower()
            for word in ("skill", "technolog", "section")
        )

        if chip_field and all(
            isinstance(item, str) and len(item) <= 100
            for item in value
        ):

            chips = "".join(
                f'<span class="rc-ap-chip">{escape(item) if item else "(empty string)"}</span>'
                for item in value
            )

            return f'<div class="rc-ap-chips">{chips}</div>'

        if all(isinstance(item, (str, int, float, bool)) for item in value):

            rows = "".join(
                f'<li>{build_preview_value(item)}</li>'
                for item in value
            )

            return f'<ul class="rc-ap-list">{rows}</ul>'

        records = "".join(
            f'<div class="rc-ap-entry">{build_preview_value(item)}</div>'
            for item in value
        )

        return f'<div class="rc-ap-records">{records}</div>'

    if isinstance(value, bool):
        value = "true" if value else "false"

    if value == "":
        return '<span class="rc-ap-muted">Not provided (empty string)</span>'

    return f'<div class="rc-ap-value">{escape(str(value))}</div>'


# Render approved information preview
def render_assessment_preview(payload):

    with st.expander(
        "Review information shared with Gemini"
    ):

        st.caption(
            "Review your professional information "
            "and assessment details before approving."
        )

        overview = []
        details = []

        for field, value in payload.items():

            card = (
                f'<div class="rc-ap-card">'
                f'<div class="rc-ap-label">{assessment_preview_label(field)}</div>'
                f'{build_preview_value(value, str(field))}'
                f'</div>'
            )

            if (
                isinstance(value, (int, float, bool))
                or (
                    isinstance(value, str)
                    and field in {
                        "job_title",
                        "target_role",
                        "company",
                        "company_name",
                        "assessment_type",
                        "career_goal",
                        "goal",
                        "target_timeline"
                    }
                )
            ):
                overview.append(card)
            else:
                details.append(card)

        st.html(
            '<div class="rc-ap-preview">'
            '<div class="rc-ap-overview">' + "".join(overview) + '</div>'
            '<div class="rc-ap-details">' + "".join(details) + '</div>'
            '</div>'
        )

    st.caption(
        "The displayed information and internal "
        "assessment instructions will be processed "
        "externally by Google Gemini."
    )


# Build numbered action items
def build_assessment_steps(items):

    if not items:

        return """
            <div class="rc-ca-empty">
                No additional activities identified.
            </div>
        """

    return "".join(
        f"""
        <div class="rc-ca-action">

            <div class="rc-ca-action-number">
                {index:02d}
            </div>

            <div class="rc-ca-action-text">
                {escape(item)}
            </div>

        </div>
        """
        for index, item in enumerate(
            items,
            start=1
        )
    )


# Render personalized AI guidance
def render_assessment_guidance(
    response,
    scope
):

    data = response["data"]

    render_assessment_header(
        "✦ PERSONALIZED AI INTELLIGENCE",
        "Turn preparation into progress.",
        data["assessment_overview"]
    )

    st.html(f"""
        <div class="rc-ca-panel rc-ca-strength">

            <div class="rc-ca-panel-title">
                Strengths to build on
            </div>

            <div class="rc-ca-chips">
                {build_assessment_chips(data["strengths"])}
            </div>

        </div>
    """)

    priorities, actions, progress = st.tabs([
        "Development priorities",
        "Improvement strategy",
        "Progress indicators"
    ])

    with priorities:

        cards = []

        for item in data["development_priorities"]:

            priority = item["priority"]

            cards.append(f"""
                <div class="rc-ca-observation">

                    <div class="rc-ca-observation-top">

                        <strong>
                            {escape(item["area"])}
                        </strong>

                        <span class="rc-ca-badge
                                     rc-ca-level-{priority}">
                            {priority.title()}
                        </span>

                    </div>

                    <p>
                        {escape(item["reason"])}
                    </p>

                    <div class="rc-ca-action-block">

                        <strong>Recommended action</strong>

                        <p>
                            {escape(item["action"])}
                        </p>

                    </div>

                </div>
            """)

        if cards:

            st.html(
                '<div class="rc-ca-grid">'
                + "".join(cards)
                + "</div>"
            )

        else:

            st.info(
                "No additional priorities identified."
            )

    with actions:

        st.html(f"""
            <div class="rc-ca-content-card">

                <div class="rc-ca-panel-title">
                    Your next steps
                </div>

                {build_assessment_steps(data["next_steps"])}

            </div>

            <div class="rc-ca-content-card">

                <div class="rc-ca-panel-title">
                    Practical development tasks
                </div>

                {build_assessment_steps(
                    data["practical_tasks"]
                )}

            </div>
        """)

    with progress:

        st.html(f"""
            <div class="rc-ca-content-card">

                <div class="rc-ca-panel-title">
                    Measure your progress
                </div>

                {build_assessment_steps(
                    data["progress_indicators"]
                )}

            </div>
        """)

        if data["review_notes"]:

            st.html(f"""
                <div class="rc-ca-panel rc-ca-development">

                    <div class="rc-ca-panel-title">
                        Important considerations
                    </div>

                    {build_assessment_steps(
                        data["review_notes"]
                    )}

                </div>
            """)

    usage = response.get("usage") or {}

    tokens = usage.get("total_tokens")

    st.caption(
        f'Model: {response.get("model", "Gemini")} · '
        f'Tokens: {tokens if tokens is not None else "N/A"}'
    )

    st.caption(response["disclaimer"])

    st.download_button(
        "Download personalized improvement strategy",
        data=json.dumps(
            response,
            indent=4,
            ensure_ascii=False
        ),
        file_name="resucore_assessment_guidance.json",
        mime="application/json",
        key=f"{scope}_guidance_download",
        use_container_width=True
    )


# Render managed AI assessment generation
def render_assessment_ai(
    user_id,
    result,
    scope
):

    st.divider()

    st.subheader(
        "Personalized improvement strategy"
    )

    configuration = validate_ai_config()

    if not configuration["success"]:

        st.info(configuration["message"])

        return

    try:

        payload = prepare_assessment_payload(
            result
        )

    except (ValueError, KeyError, TypeError):

        st.error(
            "Unable to prepare assessment information."
        )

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

    result_key = f"{scope}_ai_assessment"

    render_assessment_preview(payload)

    consent = st.checkbox(
        "I approve sharing this information "
        "with Google Gemini.",
        key=f"{request_scope}_consent"
    )

    if st.button(
        "Generate improvement strategy ↗",
        key=f"{request_scope}_generate",
        type="primary",
        disabled=not consent,
        use_container_width=True
    ):

        user = st.session_state.get("user")

        if not user or user["user_id"] != user_id:

            st.error("Authentication required.")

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
                "Creating your improvement strategy..."
            ):

                response = execute_managed_ai(
                    user_id=user_id,
                    task=payload["assessment_type"],
                    consent=consent,
                    generator=lambda: (
                        generate_assessment_guidance(
                            payload,
                            consent=consent
                        )
                    )
                )

            if response["success"]:

                st.session_state[result_key] = {
                    "user_id": user_id,
                    "fingerprint": fingerprint,
                    "response": response
                }

                st.success(response["message"])

            else:

                st.error(response["message"])

    stored = st.session_state.get(result_key)

    if not stored:
        return

    if (
        stored["user_id"] != user_id
        or stored["fingerprint"] != fingerprint
    ):

        st.info(
            "Your assessment has changed. "
            "Generate updated guidance."
        )

        return

    response = stored["response"]

    if response.get("usage_warning"):

        st.warning(response["usage_warning"])

    render_assessment_guidance(
        response,
        request_scope
    )
    
    report_type = (

        "reality_guidance"

        if result["assessment_type"] == "reality_check"
        else "readiness_guidance"
    )

    render_save_career_report(
        report_type=report_type,
        result=response,

        scope=(
            f'{request_scope}_'
            f'{response.get("request_id") or "untracked"}'
            '_guidance'
        ),

        default_title=(
            f'Improvement Strategy — {result["job_title"]}'
        )
    )

    if st.button(
        "Clear improvement strategy",
        key=f"{request_scope}_clear"
    ):

        st.session_state.pop(
            result_key,
            None
        )

        st.rerun()