import json

from html import escape

import streamlit as st

from components.ai_usage_ui import (
    render_ai_usage
)

from services.ai_history_service import (
    TASK_LABELS,
    save_generation,
    fetch_ai_history,
    fetch_ai_generation,
    remove_ai_generation
)


# Render save result controls
def render_save_ai_result(
    response,
    scope,
    default_title
):

    user = st.session_state.get("user")

    if not user:
        return

    if response.get("usage_warning"):

        st.warning(
            response["usage_warning"]
        )

    if not response.get("request_id"):

        return

    with st.container(
        key=f"{scope}_save_ai_panel"
    ):

        st.subheader(
            "Save your AI insights"
        )

        st.caption(
            "Save the generated content to "
            "your personal AI history."
        )

        title = st.text_input(
            "Result title",
            value=default_title[:150],
            max_chars=150,
            key=f"{scope}_save_ai_title"
        )

        approved = st.checkbox(
            "Save this generated content "
            "in my account history.",
            key=f"{scope}_save_ai_consent"
        )

        if st.button(
            "Save AI result",
            key=f"{scope}_save_ai_button",
            type="primary",
            disabled=not approved,
            use_container_width=True
        ):

            result = save_generation(
                user["user_id"],
                response,
                title
            )

            if result["success"]:

                st.success(
                    result["message"]
                )

            else:

                st.error(
                    result["message"]
                )


# Clear selected history record
def close_ai_history_result():

    st.session_state.pop(
        "selected_ai_generation",
        None
    )


# Render readable saved result
def render_saved_ai_result(
    user_id,
    generation_id
):

    st.button(
        "← Back to AI history",
        key="back_to_ai_history",
        on_click=close_ai_history_result
    )

    response = fetch_ai_generation(
        user_id,
        generation_id
    )

    if not response["success"]:

        st.error(response["message"])

        return

    record = response["record"]

    result = record["result_json"]

    st.subheader(record["title"])

    st.caption(
        TASK_LABELS.get(
            record["task"],
            record["task"]
        )
    )

    data = result.get("data", {})

    if record["task"] == "feedback":

        st.markdown("**Overall assessment**")

        st.text(
            data.get("overall_assessment", "")
        )

        for field in [
            "strengths",
            "ats_recommendations",
            "action_plan"
        ]:

            st.markdown(
                f'**{field.replace("_", " ").title()}**'
            )

            for item in data.get(field, []):

                st.text(item)

        st.markdown(
            "**Improvement opportunities**"
        )

        for item in data.get("improvements", []):

            st.text(item["area"])

            st.text(item["issue"])

            st.text(item["recommendation"])

    elif record["task"] == "summary":

        st.markdown("**Professional headline**")

        st.text(data.get("headline", ""))

        st.markdown("**Professional summary**")

        st.text(data.get("summary", ""))

    else:

        st.markdown("**Final resume content**")

        st.text(
            result.get(
                "final_edited_content",
                data.get("rewritten_content", "")
            )
        )

    st.caption(
        "Review all generated claims "
        "before using this content."
    )

    st.download_button(
        "Download saved AI report",
        data=json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        ),
        file_name="resucore_saved_ai_result.json",
        mime="application/json",
        key=f"saved_ai_download_{generation_id}",
        use_container_width=True
    )


# Confirm AI result deletion
@st.dialog(
    "Delete AI result?",
    dismissible=False
)
def render_ai_delete_dialog(
    user_id,
    record
):

    st.write(
        "This will permanently remove the saved "
        "AI result from your account history."
    )

    st.text(record["title"])

    st.caption(
        "Your AI usage statistics will not be reset."
    )

    with st.container(
        key="ai_delete_actions"
    ):

        left, right = st.columns(2)

        with left:

            cancelled = st.button(
                "Cancel",
                key="cancel_ai_delete",
                use_container_width=True
            )

        with right:

            confirmed = st.button(
                "Delete result",
                key="confirm_ai_delete",
                type="primary",
                use_container_width=True
            )

    if cancelled:

        st.session_state.pop(
            "ai_delete_target",
            None
        )

        st.rerun()

    if confirmed:

        user = st.session_state.get("user")

        if (
            not user
            or user["user_id"] != user_id
        ):

            st.session_state.pop(
                "ai_delete_target",
                None
            )

            st.rerun()

        response = remove_ai_generation(
            user_id,
            record["generation_id"]
        )

        if response["success"]:

            st.session_state.pop(
                "ai_delete_target",
                None
            )

            st.session_state[
                "ai_history_message"
            ] = response["message"]

            st.rerun()

        else:

            st.error(
                response["message"]
            )


# Select generation
def select_ai_result(generation_id):

    st.session_state[
        "selected_ai_generation"
    ] = generation_id


# Request result deletion
def request_ai_delete(generation_id):

    st.session_state[
        "ai_delete_target"
    ] = generation_id


# Render AI history card
def render_ai_history_card(record):

    generation_id = record["generation_id"]

    label = TASK_LABELS.get(
        record["task"],
        record["task"]
    )

    with st.container(
        key=f"ai_history_card_{generation_id}"
    ):

        st.html(f"""
            <div class="rc-ai-history-card">

                <div class="rc-ai-history-label">
                    ✦ {escape(label)}
                </div>

                <strong>
                    {escape(record["title"])}
                </strong>

                <p>
                    {escape(record["model"])}
                </p>

            </div>
        """)

        left, right = st.columns([3, 1])

        with left:

            st.button(
                "View result",
                key=f"view_ai_{generation_id}",
                type="primary",
                use_container_width=True,
                on_click=select_ai_result,
                args=(generation_id,)
            )

        with right:

            st.button(
                "Delete",
                key=f"delete_ai_{generation_id}",
                use_container_width=True,
                on_click=request_ai_delete,
                args=(generation_id,)
            )


# Main AI history workspace
def render_ai_history():

    user = st.session_state.get("user")

    if not user:
        return

    user_id = user["user_id"]

    selected = st.session_state.get(
        "selected_ai_generation"
    )

    if selected is not None:

        render_saved_ai_result(
            user_id,
            selected
        )

        return

    st.subheader("AI Intelligence & History")

    render_ai_usage(user_id)

    message = st.session_state.pop(
        "ai_history_message",
        None
    )

    if message:

        st.success(message)

    response = fetch_ai_history(
        user_id
    )

    if not response["success"]:

        st.error(response["message"])

        return

    records = response["records"]

    if not records:

        st.info(
            "Your saved AI results will appear here."
        )

        return

    search = st.text_input(
        "Search saved AI results",
        placeholder="Search by title or AI feature...",
        key="ai_history_search"
    ).strip().casefold()

    filtered = [

        record

        for record in records

        if search in record["title"].casefold()

        or search in TASK_LABELS.get(
            record["task"],
            record["task"]
        ).casefold()
    ]

    st.caption(
        f"{len(filtered)} result(s) found"
    )

    for record in filtered:

        render_ai_history_card(
            record
        )

    target = st.session_state.get(
        "ai_delete_target"
    )

    if target is not None:

        record = next(
            (
                item for item in records
                if item["generation_id"] == target
            ),
            None
        )

        if record:

            render_ai_delete_dialog(
                user_id,
                record
            )

        else:

            st.session_state.pop(
                "ai_delete_target",
                None
            )