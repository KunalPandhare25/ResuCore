import json
import time
import hashlib

from html import escape

import streamlit as st

from components.navigation import navigate_to

from services.career_action_service import (
    ACTION_ROUTES,
    fetch_action_center
)

from services.ai_career_insights_service import (
    prepare_insights_payload,
    generate_career_insights
)

from services.ai_usage_service import execute_managed_ai

from utils.ai_config import AIConfig


# Escape dynamic content
def safe(value):

    return escape(str(value))


# Render career activity milestones
def render_career_milestones(center):

    items = ""

    for item in center["milestones"]:

        recorded = item["recorded"]

        status_class = (

            "rc-ca-recorded"

            if recorded

            else "rc-ca-pending"
        )

        items += f"""
            <div class="rc-ca-milestone">

                <div class="rc-ca-status {status_class}">
                    {"✓" if recorded else "○"}
                </div>

                <div>

                    <strong>
                        {safe(item["title"])}
                    </strong>

                    <small>
                        {"Recorded" if recorded else "Pending"}
                    </small>

                </div>

            </div>
        """

    progress = center["milestone_progress"]

    st.html(f"""
        <div class="rc-ca-milestone-panel">

            <div class="rc-ca-progress-heading">

                <div>

                    <h3>Preparation milestones</h3>

                    <p>Track your completed career activities.</p>

                </div>

                <strong>
                    {center["recorded_milestones"]}/
                    {center["total_milestones"]}
                </strong>

            </div>

            <div class="rc-ca-progress-track">

                <div
                    class="rc-ca-progress-fill"
                    style="width:{progress}%"
                ></div>

            </div>

            <div class="rc-ca-milestone-grid">
                {items}
            </div>

        </div>
    """)

    st.caption(

        "Milestones measure recorded preparation "
        "activities, not professional competence."
    )


# Render recommended action cards
def render_recommended_actions(center):

    st.subheader("Recommended actions")

    actions = center["actions"]

    for start in range(0, len(actions), 2):

        columns = st.columns(2)

        for column, action in zip(

            columns,

            actions[start:start + 2]
        ):

            with column:

                action_id = action["action_id"]

                with st.container(

                    key=f"career_action_card_{action_id}"
                ):

                    st.html(f"""
                        <div class="rc-ca-action-card">

                            <h3>{safe(action["title"])}</h3>

                            <p>
                                {safe(action["description"])}
                            </p>

                        </div>
                    """)

                    st.button(

                        action["button"] + " ↗",

                        key=f"career_action_open_{action_id}",

                        use_container_width=True,

                        on_click=navigate_to,

                        args=(action["page"],)
                    )


# Render readable AI information preview
def render_context_preview(value):

    if isinstance(value, dict):

        result = ""

        for key, item in value.items():

            label = key.replace(
                "_", " "
            ).capitalize()

            result += f"""
                <div class="rc-ca-preview-field">

                    <strong>
                        {safe(label)}
                    </strong>

                    {render_context_preview(item)}

                </div>
            """

        return result

    if isinstance(value, list):

        if not value:

            return "<p>None</p>"

        return "<ul>" + "".join(

            f"<li>{render_context_preview(item)}</li>"

            for item in value

        ) + "</ul>"

    if value is None or value == "":

        return "<p>Not provided</p>"

    return f"<p>{safe(value)}</p>"


# Render AI-generated career priorities
def render_generated_insights(data):

    st.html(f"""
        <div class="rc-ca-insight-intro">

            <h3>Your personalized career insights</h3>

            <p>{safe(data["overview"])}</p>

        </div>
    """)

    for item in data["priorities"]:

        action_id = item["action_id"]

        steps = "".join(

            f"<li>{safe(step)}</li>"

            for step in item["steps"]
        )

        with st.container(

            key=f"ai_career_priority_{action_id}"
        ):

            st.html(f"""
                <div class="rc-ca-priority">

                    <h3>{safe(item["title"])}</h3>

                    <p>{safe(item["rationale"])}</p>

                    <h4>Action steps</h4>

                    <ol>{steps}</ol>

                    <div class="rc-ca-checkpoint">

                        <strong>Checkpoint</strong>

                        <p>
                            {safe(item["checkpoint"])}
                        </p>

                    </div>

                </div>
            """)

            st.button(

                "Open recommended module ↗",

                key=f"open_ai_career_{action_id}",

                on_click=navigate_to,

                args=(ACTION_ROUTES[action_id],),

                use_container_width=True
            )

    if data["review_notes"]:

        with st.expander("Important considerations"):

            for note in data["review_notes"]:

                st.text(f"• {note}")


# Render optional Gemini insights generation
def render_ai_career_insights(
    user_id,
    center
):

    scope = f"career_insights_{user_id}"

    with st.container(key="career_insights_panel"):

        st.html("""
            <div class="rc-ca-ai-heading">

                <h2>Personalized career insights</h2>

                <p>
                    Receive targeted guidance based on
                    your saved career preparation activity.
                </p>

            </div>
        """)

        target_role = st.text_input(

            "Target role (optional)",

            placeholder="Python Full Stack Developer",

            max_chars=150,

            key=f"{scope}_target_role"
        )

        payload = prepare_insights_payload(

            center,

            target_role
        )

        fingerprint = hashlib.sha256(

            json.dumps(

                payload,

                sort_keys=True,

                ensure_ascii=False,

                allow_nan=False

            ).encode("utf-8")

        ).hexdigest()

        stored = st.session_state.get(
            scope
        )

        if stored and stored["fingerprint"] != fingerprint:

            st.session_state.pop(
                scope,
                None
            )

            stored = None

        with st.expander(
            "Review information shared with Gemini"
        ):

            st.caption(

                "Only the prepared activity summary "
                "and available report indicators "
                "will be submitted."
            )

            st.html(f"""
                <div class="rc-ca-preview">
                    {render_context_preview(payload)}
                </div>
            """)

        consent = st.checkbox(

            "I agree to share this career information "
            "with Gemini.",

            key=f"{scope}_consent_{fingerprint[:16]}"
        )

        if st.button(

            "Generate personalized insights ↗",

            type="primary",

            use_container_width=True,

            disabled=not consent or stored is not None,

            key=f"{scope}_generate"
        ):

            user = st.session_state.get("user")

            if not user or user["user_id"] != user_id:

                st.error(
                    "Authentication required."
                )

                return

            cooldown_key = f"ai_last_request_{user_id}"

            now = time.time()

            last_request = st.session_state.get(

                cooldown_key,

                0
            )

            remaining = (

                AIConfig.REQUEST_COOLDOWN

                - (now - last_request)
            )

            if remaining > 0:

                st.warning(

                    f"Please wait approximately "

                    f"{remaining:.0f} seconds "

                    "before another AI request."
                )

                return

            st.session_state[cooldown_key] = now

            with st.spinner(

                "Preparing personalized career guidance..."
            ):

                response = execute_managed_ai(

                    user_id,

                    "career_insights",

                    lambda: generate_career_insights(

                        payload,

                        consent=consent
                    ),

                    consent=consent
                )

            if response["success"]:

                st.session_state[scope] = {

                    "fingerprint": fingerprint,

                    "response": response
                }

                st.rerun()

            else:

                st.error(
                    response["message"]
                )

    if stored:

        render_generated_insights(

            stored["response"]["data"]
        )


# Main career action center
def render_career_action_center(user_id):

    user = st.session_state.get("user")

    if not user or user["user_id"] != user_id:

        st.error(
            "Authentication required."
        )

        return

    response = fetch_action_center(
        user_id
    )

    if not response["success"]:

        st.warning(
            response["message"]
        )

        return

    center = response["data"]

    with st.container(key="career_action_center"):

        st.html("""
            <div class="rc-ca-heading">

                <h2>Career action center</h2>

                <p>
                    Focus on the next steps in
                    your career preparation.
                </p>

            </div>
        """)

        render_career_milestones(
            center
        )

        render_recommended_actions(
            center
        )

        render_ai_career_insights(

            user_id,

            center
        )