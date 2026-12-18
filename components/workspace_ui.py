import streamlit as st
from html import escape

from components.navigation import navigate_to
from components.resume_history_ui import render_resume_history

from components.match_history_ui import (
    render_match_history
)

from components.ai_history_ui import (
    render_ai_history
)

from components.career_history_ui import (
    render_career_history
)

from components.interview_history_ui import (
    render_interview_history
)


# Module configuration
MODULES = {
    "resume_analyzer": {
        "number": "01",
        "icon": "◫",
        "title": "Resume Analyzer",
        "description": (
            "Understand your resume quality, "
            "ATS compatibility and improvement areas."
        ),
        "features": [
            "PDF and DOCX resume extraction",
            "ATS compatibility analysis",
            "Resume improvement suggestions"
        ]
    },
    "job_matcher": {
        "number": "02",
        "icon": "◎",
        "title": "Job Matcher",
        "description": (
            "Discover how closely your resume "
            "matches a target job."
        ),
        "features": [
            "Job description analysis",
            "Skill compatibility matching",
            "Semantic similarity analysis"
        ]
    },
    "career_gap": {
        "number": "03",
        "icon": "◈",
        "title": "Career Gap Analyzer",
        "description": (
            "Identify missing skills and build "
            "a personalized learning roadmap."
        ),
        "features": [
            "Missing skill identification",
            "Learning priorities",
            "Personalized career roadmap"
        ]
    },
    "mock_interview": {
        "number": "04",
        "icon": "☷",
        "title": "Mock Interview",
        "description": (
            "Prepare for technical and HR "
            "interviews with AI assistance."
        ),
        "features": [
            "Personalized interview questions",
            "Answer evaluation",
            "Performance feedback"
        ]
    },
    "resume_rewriter": {
        "number": "05",
        "icon": "✎",
        "title": "Resume Rewriter",
        "description": (
            "Improve your resume wording "
            "without changing your actual experience."
        ),
        "features": [
            "Professional summary improvement",
            "Resume bullet-point rewriting",
            "Job-specific optimization"
        ]
    },
    "career_predictor": {
        "number": "06",
        "icon": "↗",
        "title": "Career Path Predictor",
        "description": (
            "Explore career opportunities "
            "based on your existing skills."
        ),
        "features": [
            "Suitable career recommendations",
            "Alternative career paths",
            "Skill development guidance"
        ]
    },
    "reality_check": {
        "number": "07",
        "icon": "◇",
        "title": "Reality Check",
        "description": (
            "Evaluate your career expectations "
            "against your current preparation."
        ),
        "features": [
            "Career preparation assessment",
            "Realistic timeline evaluation",
            "Personalized improvement guidance"
        ]
    },
    "job_readiness": {
        "number": "08",
        "icon": "◉",
        "title": "Job Readiness",
        "description": (
            "Understand your preparation "
            "for a selected job opportunity."
        ),
        "features": [
            "Job-specific readiness assessment",
            "Performance breakdown",
            "30-day improvement plan"
        ]
    }
}


# Reusable module page
def render_module_page(page):

    module = MODULES.get(page)

    if module is None:
        st.error("Page not found.")
        return

    st.caption(f"WORKSPACE / {module['title'].upper()}")

    st.html(f"""
        <div class="rc-workspace-heading">
            <div class="rc-workspace-icon">
                {module['icon']}
            </div>

            <div class="rc-eyebrow">
                MODULE {module['number']}
            </div>

            <div class="rc-workspace-title">
                {module['title']}
            </div>

            <div class="rc-workspace-description">
                {module['description']}
            </div>
        </div>
    """)

    st.subheader("What you can do here")

    for feature in module["features"]:
        st.write(f"✓ {feature}")

    st.html("""
        <div class="rc-empty-state">
            <div class="rc-empty-icon">◇</div>
            <h3>Intelligence in progress.</h3>
            <p>
                This module is currently under development.
                Its functionality will be available
                in an upcoming milestone.
            </p>
        </div>
    """)

    st.button(
        "← Back to overview",
        key=f"back_{page}",
        on_click=navigate_to,
        args=("dashboard",)
    )


# User profile and resume history
def render_profile():

    user = st.session_state.get("user")

    if not user:
        st.stop()

    full_name = escape(
        user["full_name"]
    )

    email = escape(
        user["email"]
    )

    name = user["full_name"].strip()

    initial = escape(
        name[0].upper() if name else "U"
    )

    st.caption("ACCOUNT / PROFILE & HISTORY")

    st.html(f"""
        <div class="rc-profile-card">

            <div class="rc-profile-avatar">
                {initial}
            </div>

            <div>

                <div class="rc-profile-name">
                    {full_name}
                </div>

                <div class="rc-profile-email">
                    {email}
                </div>

                <div class="rc-profile-status">
                    ResuCore member
                </div>

            </div>

        </div>
    """)
    
    section = st.radio(
        "Profile workspace",
        options=[
            "Resume history",
            "Job match history",
            "AI history",
            "Career history",
            "Interview history",
            "Account information"
        ],
        horizontal=True,
        label_visibility="collapsed",
        key="profile_workspace_section"
    )

    if section == "Resume history":

        render_resume_history()

    elif section == "Job match history":

        render_match_history()

    elif section == "AI history":

        render_ai_history()

    elif section == "Career history":

        render_career_history()
        
    elif section == "Interview history":

        render_interview_history()

    else:

        st.subheader("Account information")

        st.text_input(
            "Full name",
            value=user["full_name"],
            disabled=True
        )

        st.text_input(
            "Email address",
            value=user["email"],
            disabled=True
        )

        st.caption(
            "Your account information is currently read-only."
        )