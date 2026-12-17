
import streamlit as st
from pathlib import Path

from config import Config
from components.auth_ui import render_auth_page
from components.dashboard_ui import render_dashboard

from utils.theme_manager import apply_theme

# Application configuration
st.set_page_config(
    page_title=Config.APP_NAME,
    page_icon="📄",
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

    css = css_path.read_text(
        encoding="utf-8"
    )

    if not css.strip():

        st.error(
            f"Stylesheet is empty: {filename}"
        )

        st.stop()

    st.html(f"<style>{css}</style>")


# Initialize session state
def initialize_session():

    defaults = {
        "user": None,
        "auth_mode": "login",
        "current_page": "dashboard"
    }

    for key, value in defaults.items():

        if key not in st.session_state:
            st.session_state[key] = value


# Authentication layout
def show_authentication():

    st.html("""
        <style>
            [data-testid="stSidebar"] {
                display: none;
            }

            [data-testid="stSidebarCollapsedControl"] {
                display: none;
            }
        </style>
    """)

    render_auth_page()


# Main application
def main():

    initialize_session()

    load_css("style.css")

    if st.session_state["user"] is None:

        show_authentication()

    else:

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
        
        apply_theme()

        render_dashboard()


if __name__ == "__main__":
    main()
