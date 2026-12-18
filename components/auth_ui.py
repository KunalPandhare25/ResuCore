import streamlit as st

from services.auth_service import register_user, login_user

from services.session_service import start_session

# Navigation header
def render_header():
    st.html("""
        <div class="rc-header">
            <div class="rc-logo">
                <div class="rc-logo-icon">R</div>
                resucore<span>.</span>
            </div>
            <div class="rc-header-label">
                CAREER INTELLIGENCE PLATFORM
            </div>
        </div>
    """)


# Career intelligence preview
def render_brand_panel():
    st.html("""
        <div class="rc-showcase">

            <div class="rc-decoration"></div>

            <div class="rc-showcase-label">
                ✦ BUILT FOR WHAT'S NEXT
            </div>

            <div class="rc-showcase-title">
                Potential meets
                <span>possibility.</span>
            </div>

            <div class="rc-showcase-description">
                Understand where you stand.
                Discover where you can go.
            </div>

            <div class="rc-analysis-card">

                <div class="rc-analysis-header">
                    <div class="rc-analysis-icon">✦</div>
                    <div>
                        <div class="rc-analysis-title">
                            Resume intelligence
                        </div>
                        <div class="rc-analysis-caption">
                            Illustrative analysis
                        </div>
                    </div>
                </div>

                <div class="rc-analysis-body">

                    <div class="rc-score-ring">
                        <div class="rc-score-center">
                            <strong>86</strong>
                            <small>ATS SCORE</small>
                        </div>
                    </div>

                    <div class="rc-skill-bars">

                        <div class="rc-bar-label">
                            <span>Structure</span>
                            <span>92%</span>
                        </div>
                        <div class="rc-bar-track">
                            <div style="width:92%"></div>
                        </div>

                        <div class="rc-bar-label">
                            <span>Skills</span>
                            <span>78%</span>
                        </div>
                        <div class="rc-bar-track">
                            <div style="width:78%"></div>
                        </div>

                        <div class="rc-bar-label">
                            <span>Readability</span>
                            <span>88%</span>
                        </div>
                        <div class="rc-bar-track">
                            <div style="width:88%"></div>
                        </div>

                    </div>
                </div>
            </div>

            <div class="rc-feature-grid">

                <div class="rc-feature">
                    <div class="rc-feature-icon">◎</div>
                    <strong>Career clarity</strong>
                    <small>Know your strengths</small>
                </div>

                <div class="rc-feature">
                    <div class="rc-feature-icon">↗</div>
                    <strong>Smarter growth</strong>
                    <small>Find your next step</small>
                </div>

            </div>

            <div class="rc-showcase-footer">
                ANALYZE. IMPROVE. ADVANCE.
            </div>

        </div>
    """)


# Form heading
def render_form_heading(register=False):

    if register:
        label = "01 / GET STARTED"
        title = "Build your future."
        subtitle = (
            "One account. A smarter approach "
            "to your career."
        )
    else:
        label = "01 / YOUR WORKSPACE"
        title = "Welcome back."
        subtitle = (
            "Pick up where you left off "
            "on your career journey."
        )

    st.html(f"""
        <div class="rc-form-heading">
            <div class="rc-eyebrow">{label}</div>
            <div class="rc-form-title">{title}</div>
            <div class="rc-form-subtitle">
                {subtitle}
            </div>
        </div>
    """)


# Create authenticated session
def start_user_session(user):

    start_session(
        st.session_state,
        user
    )

    st.rerun()

# Process login form submission
def submit_login():

    email = st.session_state.get(
        "login_email",
        ""
    )

    password = st.session_state.get(
        "login_password",
        ""
    )

    success, message, user = login_user(
        email,
        password
    )

    if success:

        start_session(
            st.session_state,
            user
        )

    else:

        st.session_state["login_error"] = message

        st.session_state["login_password"] = ""
        
        
# Login form
def render_login():

    render_form_heading()

    notice = st.session_state.pop(
        "auth_notice",
        None
    )

    if notice:

        if notice == "You have been signed out.":
            st.success(notice)

        else:
            st.warning(notice)
            
    if st.session_state.pop(
        "registration_success",
        False
    ):

        st.success(
            "Account created! Sign in to continue."
        )

    with st.form(
        "login_form",
        clear_on_submit=False
    ):

        st.text_input(
            "Email address",
            placeholder="name@example.com",
            key="login_email"
        )

        st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password",
            key="login_password"
        )

        st.form_submit_button(
            "Sign in ↗",
            type="primary",
            use_container_width=True,
            on_click=submit_login
        )

    error = st.session_state.pop(
        "login_error",
        None
    )

    if error:
        st.error(error)

    st.html("""
        <div class="rc-switch-label">
            New to ResuCore?
        </div>
    """)

    if st.button(
        "Create an account",
        key="open_register",
        use_container_width=True
    ):

        st.session_state["auth_mode"] = "register"

        st.rerun()


# Registration form
def render_register():

    render_form_heading(register=True)

    with st.form(
        "register_form",
        clear_on_submit=True
    ):

        full_name = st.text_input(
            "Full name",
            placeholder="Enter your name"
        )

        email = st.text_input(
            "Email address",
            placeholder="name@example.com"
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Create a strong password",
            help=(
                "Minimum 8 characters, including an uppercase "
                "letter, lowercase letter, number and special character."
            )
        )

        st.html("""
            <div class="rc-password-rules">
                <div class="rc-password-heading">
                    Password requirements
                </div>

                <div>✓ Minimum 8 characters</div>
                <div>✓ One uppercase letter (A-Z)</div>
                <div>✓ One lowercase letter (a-z)</div>
                <div>✓ One number (0-9)</div>
                <div>✓ One special character (@, #, $, !)</div>
            </div>
        """)

        confirm_password = st.text_input(
            "Confirm password",
            type="password",
            placeholder="Repeat your password"
        )

        submitted = st.form_submit_button(
            "Create my account ↗",
            type="primary",
            use_container_width=True
        )

    if submitted:

        with st.spinner("Creating your account..."):

            success, message = register_user(
                full_name,
                email,
                password,
                confirm_password
            )

            if success:

                # Automatically authenticate new user
                login_success, login_message, user = login_user(
                    email,
                    password
                )

        if success:

            if login_success:

                start_user_session(user)

            else:

                # Redirect to login if automatic login fails
                st.session_state["auth_mode"] = "login"
                st.session_state["registration_success"] = True

                st.rerun()

        else:

            st.error(message)

    st.html("""
        <div class="rc-switch-label">
            Already a member?
        </div>
    """)

    if st.button(
        "Sign in instead",
        key="open_login",
        use_container_width=True
    ):
        st.session_state["auth_mode"] = "login"
        st.rerun()


# Application footer
def render_footer():

    st.html("""
        <div class="rc-footer">
            <span>© 2026 ResuCore</span>
            <span>
                Understand your resume.
                Unlock your potential.
            </span>
        </div>
    """)


# Authentication layout
def render_auth_page():

    with st.container(key="auth_layout"):

        render_header()

        left, right = st.columns(
            [1, 1.05],
            gap="large"
        )

        with left:

            with st.container(
                key="auth_form_panel"
            ):

                if (
                    st.session_state["auth_mode"]
                    == "register"
                ):
                    render_register()

                else:
                    render_login()

        with right:
            render_brand_panel()

        render_footer()