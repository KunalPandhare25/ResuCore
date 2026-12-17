from datetime import datetime, timezone
from html import escape

import streamlit as st

from services.career_export_service import (
    prepare_career_export,
    export_career_json,
    export_career_csv
)

from services.career_pdf_service import (
    generate_career_pdf
)

from services.trends_service import TREND_PERIODS


# Format generated report date
def format_generated_date(value):

    try:

        generated = datetime.fromisoformat(value)

        return generated.astimezone(
            timezone.utc
        ).strftime(
            "%d %b %Y, %H:%M UTC"
        )

    except (ValueError, TypeError):

        return str(value)


# Render available document formats
def render_export_formats():

    st.html("""
        <div class="rc-ce-format-grid">

            <div class="rc-ce-format">

                <span class="rc-ce-extension">
                    PDF
                </span>

                <h3>Career report</h3>

                <p>
                    A professionally formatted summary
                    of your career preparation, performance
                    and recommended actions.
                </p>

            </div>

            <div class="rc-ce-format">

                <span class="rc-ce-extension">
                    CSV
                </span>

                <h3>Analytics spreadsheet</h3>

                <p>
                    Analyze your saved activity and
                    interview performance using Excel
                    or other spreadsheet applications.
                </p>

            </div>

            <div class="rc-ce-format">

                <span class="rc-ce-extension">
                    JSON
                </span>

                <h3>Structured data</h3>

                <p>
                    Export detailed career analytics
                    in a machine-readable format.
                </p>

            </div>

        </div>
    """)


# Render report overview
def render_report_preview(report):

    activity = report["all_time_activity"]

    period_activity = report["period_activity"]

    combined_total = sum(
        activity.values()
    )

    metrics = [

        (
            "All-time saved items",
            combined_total
        ),

        (
            "Period activity",
            period_activity["total_activity"]
        ),

        (
            "Active days",
            period_activity["active_days"]
        ),

        (
            "Interview groups",
            len(report["interview_progress"])
        )
    ]

    cards = ""

    for label, value in metrics:

        cards += f"""
            <div class="rc-ce-preview-metric">

                <span>
                    {escape(label)}
                </span>

                <strong>
                    {value}
                </strong>

            </div>
        """

    st.html(f"""
        <div class="rc-ce-preview-grid">
            {cards}
        </div>
    """)


# Render downloadable report files
def render_downloads(stored, scope):

    report = stored["report"]

    period = report["reporting_period"]

    start = escape(
        period["start_date"]
    )

    end = escape(
        period["end_date"]
    )

    generated_at = escape(

        format_generated_date(
            report["generated_at"]
        )
    )

    st.html(f"""
        <div class="rc-ce-ready">

            <div>

                <h3>Your report is ready</h3>

                <p>
                    {start} to {end}
                </p>

                <small>
                    Generated {generated_at}
                </small>

            </div>

            <span class="rc-ce-ready-icon">
                ✓
            </span>

        </div>
    """)

    render_report_preview(report)

    if stored["ai_requested"]:

        if stored["ai_included"]:

            st.success(
                "Personalized AI insights are included."
            )

        else:

            st.warning(

                "The previously generated AI insights "
                "no longer match your current career "
                "information. This report excludes them."
            )

    date_suffix = period["end_date"]

    left, middle, right = st.columns(3)

    with left:

        st.download_button(

            "Download PDF",

            data=stored["pdf"],

            file_name=(

                f"resucore_career_report_"
                f"{date_suffix}.pdf"
            ),

            mime="application/pdf",

            type="primary",

            use_container_width=True,

            key=f"{scope}_pdf"
        )

    with middle:

        st.download_button(

            "Download CSV",

            data=stored["csv"],

            file_name=(

                f"resucore_analytics_"
                f"{date_suffix}.csv"
            ),

            mime="text/csv",

            use_container_width=True,

            key=f"{scope}_csv"
        )

    with right:

        st.download_button(

            "Download JSON",

            data=stored["json"],

            file_name=(

                f"resucore_career_data_"
                f"{date_suffix}.json"
            ),

            mime="application/json",

            use_container_width=True,

            key=f"{scope}_json"
        )

    st.caption(

        "This report is a snapshot of your saved "
        "career activity. Generate a new report "
        "to include recent changes."
    )


# Generate downloadable report snapshot
def prepare_downloads(
    user_id,
    days,
    include_ai,
    stored_insights,
    target_role
):

    response = prepare_career_export(

        user_id,

        days,

        stored_insights=(

            stored_insights

            if include_ai

            else None
        ),

        target_role=target_role
    )

    if not response["success"]:

        return response

    report = response["report"]

    try:

        return {

            "success": True,

            "data": {

                "options": (
                    days,
                    include_ai
                ),

                "report": report,

                "pdf": generate_career_pdf(report),

                "csv": export_career_csv(report),

                "json": export_career_json(report),

                "ai_requested": include_ai,

                "ai_included": (
                    response["ai_insights_included"]
                )
            }
        }

    except Exception:

        return {

            "success": False,

            "message": (
                "Unable to generate downloadable reports."
            )
        }


# Main career report interface
def render_career_exports(user_id):

    user = st.session_state.get("user")

    if not user or user["user_id"] != user_id:

        st.error("Authentication required.")

        return

    scope = f"career_export_{user_id}"

    insights_scope = f"career_insights_{user_id}"

    stored_insights = st.session_state.get(
        insights_scope
    )

    with st.container(key="career_exports"):

        st.html("""
            <div class="rc-ce-heading">

                <h2>Career reports &amp; exports</h2>

                <p>
                    Download and review your complete
                    career preparation summary.
                </p>

            </div>
        """)

        render_export_formats()

        with st.container(
            key="career_export_configuration"
        ):

            days = st.selectbox(

                "Reporting period",

                options=TREND_PERIODS,

                index=1,

                format_func=lambda value: (

                    f"Last {value} days"
                ),

                key=f"{scope}_period"
            )

            requested_ai = st.checkbox(

                "Include personalized AI career insights",

                disabled=stored_insights is None,

                key=f"{scope}_include_ai"
            )

            include_ai = bool(

                requested_ai

                and stored_insights is not None
            )

            if stored_insights is None:

                st.caption(

                    "Generate insights in the Career "
                    "Action Center to include them."
                )

            st.caption(

                "Reports exclude original resume files, "
                "job descriptions and interview answers. "
                "Review your report before sharing it."
            )

            selected_options = (
                days,
                include_ai
            )

            stored = st.session_state.get(
                scope
            )

            # Clear downloads when options change
            if (

                stored

                and stored["options"] != selected_options
            ):

                st.session_state.pop(
                    scope,
                    None
                )

                stored = None

            if st.button(

                "Generate career report ↗",

                type="primary",

                use_container_width=True,

                key=f"{scope}_generate"
            ):

                with st.spinner(

                    "Preparing your career report..."
                ):

                    response = prepare_downloads(

                        user_id,

                        days,

                        include_ai,

                        stored_insights,

                        st.session_state.get(

                            f"{insights_scope}_target_role",

                            ""
                        )
                    )

                if response["success"]:

                    stored = response["data"]

                    st.session_state[scope] = stored

                else:

                    st.error(
                        response["message"]
                    )

                    return

        if stored:

            render_downloads(

                stored,

                scope
            )