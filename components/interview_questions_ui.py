import json

from html import escape

import streamlit as st


CATEGORY_LABELS = {
    "technical": "Technical",
    "hr": "Human Resources",
    "behavioral": "Behavioral",
    "project": "Project-based"
}


# Render interview generation summary
def render_interview_question_summary(response):

    configuration = response["configuration"]

    data = response["data"]

    st.html(f"""
        <div class="rc-iv-result-hero">

            <div class="rc-iv-eyebrow">
                ✦ YOUR PERSONALIZED INTERVIEW
            </div>

            <div class="rc-iv-hero-title">
                Ready for your next challenge.
            </div>

            <p>
                {escape(data["interview_overview"])}
            </p>

            <div class="rc-iv-result-role">

                {escape(configuration["target_role"])}

            </div>

        </div>
    """)

    metrics = [
        (
            "INTERVIEW FORMAT",
            configuration["interview_type"]
        ),
        (
            "DIFFICULTY",
            configuration["difficulty"]
        ),
        (
            "QUESTIONS",
            str(configuration["question_count"])
        )
    ]

    cards = "".join(

        f"""
        <div class="rc-iv-metric">

            <div class="rc-iv-section-label">
                {escape(label)}
            </div>

            <strong>{escape(value)}</strong>

        </div>
        """

        for label, value in metrics
    )

    st.html(
        '<div class="rc-iv-metrics">'
        + cards
        + "</div>"
    )


# Render generated question preview
def render_interview_questions(
    response,
    scope
):

    render_interview_question_summary(
        response
    )

    data = response["data"]

    questions = data["questions"]

    st.subheader("Your interview question set")

    st.caption(
        "Review the generated practice questions. "
        "Evaluation criteria remain hidden during practice."
    )

    for item in questions:

        category = CATEGORY_LABELS.get(
            item["category"],
            item["category"]
        )

        st.html(f"""
            <div class="rc-iv-question">

                <div class="rc-iv-question-top">

                    <div class="rc-iv-question-number">

                        {item["question_number"]:02d}

                    </div>

                    <div class="rc-iv-question-meta">

                        <div class="rc-iv-section-label">
                            QUESTION {item["question_number"]:02d}
                        </div>

                        <strong>
                            {escape(category)}
                        </strong>

                    </div>

                    <span class="rc-iv-difficulty">

                        {escape(item["difficulty"])}

                    </span>

                </div>

                <div class="rc-iv-question-text">

                    {escape(item["question"])}

                </div>

                <div class="rc-iv-focus">

                    Focus: {escape(item["focus_area"])}

                </div>

            </div>
        """)

    if data["preparation_notes"]:

        notes = "".join(

            f"""
            <div class="rc-iv-note">

                <span>✦</span>

                <div>{escape(note)}</div>

            </div>
            """

            for note in data["preparation_notes"]
        )

        st.html(
            '<div class="rc-iv-notes">'
            '<strong>Preparation considerations</strong>'
            + notes
            + "</div>"
        )

    public_questions = [

        {
            "question_number": item["question_number"],
            "category": item["category"],
            "difficulty": item["difficulty"],
            "question": item["question"],
            "focus_area": item["focus_area"]
        }

        for item in questions
    ]

    public_report = {

        "configuration": response["configuration"],

        "interview_overview": data["interview_overview"],

        "questions": public_questions
    }

    st.caption(response["disclaimer"])

    st.download_button(

        "Download interview practice questions",

        data=json.dumps(
            public_report,
            indent=4,
            ensure_ascii=False
        ),

        file_name="resucore_interview_questions.json",

        mime="application/json",

        key=f"{scope}_question_download",

        use_container_width=True
    )