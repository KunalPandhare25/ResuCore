
import json

from html import escape

import streamlit as st


# Render skill or action verb chips
def render_rewriter_chips(
    values,
    variant="positive"
):

    if not values:

        st.caption("No items identified.")

        return

    variant = (
        "warning"
        if variant == "warning"
        else "positive"
    )

    chips = "".join(

        f'<span class="rc-rw-chip '
        f'rc-rw-chip-{variant}">'
        f'{escape(item)}</span>'

        for item in values
    )

    st.html(
        '<div class="rc-rw-chips">'
        + chips
        + "</div>"
    )


# Render writing improvement items
def render_rewriter_items(items):

    if not items:

        st.caption(
            "No additional items identified."
        )

        return

    for item in items:

        st.html(f"""
            <div class="rc-rw-list-item">
                <span class="rc-rw-list-dot"></span>
                <span>{escape(item)}</span>
            </div>
        """)


# Render original and improved content
def render_content_comparison(
    response,
    scope
):

    original = response["original_content"]

    improved = response["data"][
        "rewritten_content"
    ]

    st.subheader("Compare original and improved content")

    left, right = st.columns(2)

    with left:

        st.html(f"""
            <div class="rc-rw-comparison-card">

                <div class="rc-rw-comparison-label">
                    ORIGINAL CONTENT
                </div>

                <div class="rc-rw-content">{escape(original)}</div>

                <div class="rc-rw-word-count">
                    {len(original.split())} words
                </div>

            </div>
        """)

    with right:

        st.html(f"""
            <div class="rc-rw-comparison-card
                        rc-rw-improved">

                <div class="rc-rw-comparison-label">
                    ✦ AI-IMPROVED CONTENT
                </div>

                <div class="rc-rw-content">{escape(improved)}</div>

                <div class="rc-rw-word-count">
                    {len(improved.split())} words
                </div>

            </div>
        """)

    first, second, third = st.columns(3)

    with first:

        st.metric(
            "Original words",
            len(original.split())
        )

    with second:

        st.metric(
            "Improved words",
            len(improved.split())
        )

    with third:

        st.metric(
            "Writing improvements",
            len(
                response["data"]["improvements"]
            )
        )


# Render editable generated content
def render_content_editor(
    response,
    scope
):

    st.subheader("Edit your resume content")

    st.caption(
        "Review and edit the generated content before downloading. "
        "AI history retains the original generated response."
    )

    edited_content = st.text_area(
        "Final resume content",
        value=response["data"]["rewritten_content"],
        height=220,
        max_chars=6000,
        key=f"{scope}_editor"
    )

    st.caption(
        f"{len(edited_content.split())} words"
    )

    return edited_content


# Render AI writing insights
def render_writing_insights(response):

    data = response["data"]

    st.subheader("What was improved")

    render_rewriter_items(
        data["improvements"]
    )

    st.subheader("Highlighted skills")

    render_rewriter_chips(
        data["highlighted_skills"]
    )

    st.subheader("Suggested action verbs")

    render_rewriter_chips(
        data["suggested_action_verbs"]
    )

    st.subheader("Potential skill gaps")

    render_rewriter_chips(
        data["potential_skill_gaps"],
        "warning"
    )

    st.caption(
        "Potential gaps require manual review. "
        "Do not add unverified skills to your resume."
    )

    if data["review_notes"]:

        st.subheader("Before using this content")

        render_rewriter_items(
            data["review_notes"]
        )


# Render content downloads
def render_rewriter_downloads(
    response,
    edited_content,
    scope
):

    report = {
        **response,
        "final_edited_content": edited_content
    }

    left, right = st.columns(2)

    with left:

        st.download_button(
            "Download final content (TXT)",
            data=edited_content,
            file_name="resucore_rewritten_resume.txt",
            mime="text/plain",
            key=f"{scope}_text_download",
            disabled=not edited_content.strip(),
            use_container_width=True
        )

    with right:

        st.download_button(
            "Download writing report (JSON)",
            data=json.dumps(
                report,
                indent=4,
                ensure_ascii=False
            ),
            file_name="resucore_rewriting_report.json",
            mime="application/json",
            key=f"{scope}_json_download",
            disabled=not edited_content.strip(),
            use_container_width=True
        )


# Render complete rewriting results
def render_rewriter_results(
    response,
    scope
):

    render_content_comparison(
        response,
        scope
    )

    editor_tab, insights_tab = st.tabs([
        "Edit final content",
        "Writing insights"
    ])

    with editor_tab:

        edited_content = render_content_editor(
            response,
            scope
        )

        render_rewriter_downloads(
            response,
            edited_content,
            scope
        )

    with insights_tab:

        render_writing_insights(
            response
        )

    usage = response.get("usage", {})

    st.caption(
        f'Model: {response["model"]} · '
        f'Total tokens: '
        f'{usage.get("total_tokens") or "N/A"}'
    )

    st.caption(
        response["disclaimer"]
    )
