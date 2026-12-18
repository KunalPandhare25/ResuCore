import streamlit as st

from utils.theme_manager import (
    render_theme_selector
)

from html import escape

from services.browser_session_service import (
    refresh_browser_session
)

from utils.browser_auth_config import (
    BrowserAuthConfig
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

    if not refresh_browser_session():
        return

    valid_pages = {
        item[0] for item in NAVIGATION
    }

    if page in valid_pages:

        st.session_state["current_page"] = page

        st.query_params["page"] = page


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

        logout_url = escape(
            BrowserAuthConfig.AUTH_URL + "/auth/logout"
        )

        st.html(f"""
            <a
                href="{logout_url}"
                target="_self"
                style="
                    display: block;
                    text-align: center;
                    padding: 12px;
                    color: #E6EFEA;
                    font-weight: 600;
                    text-decoration: none;
                "
            >
                Sign out ↗
            </a>
        """)

    return current_page

# Restore active page after browser refresh
def restore_current_page():

    valid_pages = {
        item[0] for item in NAVIGATION
    }

    page = st.query_params.get(
        "page",
        "dashboard"
    )

    if page not in valid_pages:

        page = "dashboard"

    st.session_state["current_page"] = page

    theme = st.query_params.get(
        "theme",
        "light"
    )

    if theme not in {"light", "dark"}:

        theme = "light"

    st.session_state["rc_theme_mode"] = theme

    if (
        st.session_state.get("rc_theme_selector")
        != theme
    ):

        st.session_state["rc_theme_selector"] = theme