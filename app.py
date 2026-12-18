import streamlit as st
from pathlib import Path

from config import Config

from html import escape

from utils.browser_auth_config import (
    BrowserAuthConfig,
    validate_browser_auth_config
)

from services.browser_session_service import (
    refresh_browser_session
)

from components.dashboard_ui import render_dashboard

from utils.theme_manager import apply_theme

from services.session_service import (
    initialize_session
)

from components.navigation import (
    restore_current_page
)

from utils.asset_cache import read_stylesheet

from utils.error_handler import handle_application_error

# Application configuration
st.set_page_config(
    page_title=Config.APP_NAME,
    page_icon=str(
        Path(__file__).resolve().parent / "assets" / "favicon.png"
    ),
    layout="wide",
    initial_sidebar_state="auto"
)


# Project directory
BASE_DIR = Path(__file__).resolve().parent


# Load stylesheet
def load_css(filename):

    css_path = BASE_DIR / "assets" / filename

    if not css_path.is_file():

        st.error(
            f"Stylesheet not found: {filename}"
        )

        st.stop()

    css = read_stylesheet(css_path)

    if not css.strip():

        st.error(
            f"Stylesheet is empty: {filename}"
        )

        st.stop()

    st.html(f"<style>{css}</style>")


# Authentication gateway entry
def show_authentication():

    st.html("""
        <style>
            [data-testid="stSidebar"],
            [data-testid="stSidebarCollapsedControl"] {
                display: none;
            }
        </style>
    """)

    notice = st.session_state.pop(
        "auth_notice",
        None
    )

    if notice:
        st.warning(notice)

    login_url = escape(
        BrowserAuthConfig.AUTH_URL + "/auth/login"
    )

    st.html(f"""
        <div style="
            max-width: 500px;
            margin: 100px auto;
            text-align: center;
        ">

            <h1>Welcome to ResuCore.</h1>

            <p>
                Sign in to access your career workspace.
            </p>

            <a href="{login_url}" target="_self"
               style="
                    display: inline-block;
                    background: #192C27;
                    color: white;
                    padding: 15px 35px;
                    border-radius: 10px;
                    text-decoration: none;
                    margin-top: 20px;
               ">
                Continue to sign in ↗
            </a>

        </div>
    """)


# Main application
def main():

    validate_browser_auth_config()

    initialize_session(
        st.session_state
    )

    load_css("style.css")

    # Restore browser authentication
    authenticated = refresh_browser_session()

    # Display authentication for invalid sessions
    if not authenticated:

        show_authentication()

        return

    # Restore previously selected page
    restore_current_page()

    # Load protected workspace stylesheets
    load_css("dashboard.css")
    load_css("resume.css")
    load_css("profile.css")
    load_css("history.css")
    load_css("ats.css")
    load_css("matcher.css")
    load_css("similarity.css")
    load_css("compatibility.css")
    load_css("match_history.css")
    load_css("ai_resume.css")
    load_css("rewriter.css")
    load_css("ai_history.css")
    load_css("career_gap.css")
    load_css("career_paths.css")
    load_css("career_assessment.css")
    load_css("career_history.css")
    load_css("interview.css")
    load_css("interview_performance.css")
    load_css("interview_history.css")
    load_css("analytics.css")
    load_css("trends.css")
    load_css("theme.css")
    load_css("career_actions.css")
    load_css("career_export.css")

    # Apply selected appearance
    apply_theme()

    # Render authenticated dashboard
    render_dashboard()


if __name__ == "__main__":

    try:

        main()

    except Exception as error:

        message = handle_application_error(
            "Application",
            error
        )

        st.error(message)

        st.stop()