import streamlit as st

from utils.theme_manager import (
    render_theme_selector
)

# Application navigation
NAVIGATION = [
    ("dashboard", "Overview", "▦"),
    ("resume_analyzer", "Resume Analyzer", "◫"),
    ("job_matcher", "Job Matcher", "◎"),
    ("career_gap", "Career Gap Analyzer", "◈"),
    ("mock_interview", "Mock Interview", "☷"),
    ("resume_rewriter", "Resume Rewriter", "✎"),
    ("career_predictor", "Career Paths", "↗"),
    ("reality_check", "Reality Check", "◇"),
    ("job_readiness", "Job Readiness", "◉"),
    ("profile", "Profile & History", "○")
]


# Change active page
def navigate_to(page):

    valid_pages = {
        item[0] for item in NAVIGATION
    }

    if page in valid_pages:
        st.session_state["current_page"] = page


# Sign out
def logout():

    st.session_state.clear()

    st.session_state["user"] = None
    st.session_state["auth_mode"] = "login"
    st.session_state["current_page"] = "dashboard"


# Render navigation
def render_navigation():

    user = st.session_state.get("user")

    if not user:
        st.stop()

    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "dashboard"

    current_page = st.session_state["current_page"]

    with st.sidebar:

        st.html("""
            <div class="rc-sidebar-brand">
                <div class="rc-sidebar-logo">R</div>
                <div>
                    <div class="rc-sidebar-name">
                        resucore.
                    </div>
                    <div class="rc-sidebar-caption">
                        Career intelligence
                    </div>
                </div>
            </div>
        """)

        st.html("""
            <div class="rc-nav-label">
                WORKSPACE
            </div>
        """)

        for page, label, icon in NAVIGATION:

            if page == "profile":
                st.html("""
                    <div class="rc-nav-label">
                        ACCOUNT
                    </div>
                """)

            st.button(
                f"{icon}  {label}",
                key=f"nav_{page}",
                type=(
                    "primary"
                    if current_page == page
                    else "secondary"
                ),
                use_container_width=True,
                on_click=navigate_to,
                args=(page,)
            )

        st.divider()

        render_theme_selector()

        st.divider()

        st.write(user["full_name"])
        st.caption(user["email"])

        st.button(
            "Sign out ↗",
            key="logout_button",
            use_container_width=True,
            on_click=logout
        )

    return current_page