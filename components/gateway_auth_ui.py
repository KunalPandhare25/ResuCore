from html import escape
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent


# Load existing ResuCore stylesheet
def load_auth_styles():

    css_path = BASE_DIR / "assets" / "style.css"

    return css_path.read_text(
        encoding="utf-8"
    )


# Render original ResuCore branding
def render_brand_panel():

    return """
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
    """


# Render registration password requirements
def render_password_requirements():

    return """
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
    """


# Render login or registration fields
def render_form_fields(register=False):

    name_field = """

        <div class="rc-native-field">

            <label for="full_name">Full name</label>

            <input
                id="full_name"
                name="full_name"
                placeholder="Enter your name"
                autocomplete="name"
                maxlength="100"
                required
            >

        </div>

    """ if register else ""

    confirm_field = f"""

        {render_password_requirements()}

        <div class="rc-native-field">

            <label for="confirm_password">
                Confirm password
            </label>

            <input
                id="confirm_password"
                name="confirm_password"
                type="password"
                placeholder="Repeat your password"
                autocomplete="new-password"
                maxlength="72"
                required
            >

        </div>

    """ if register else ""

    password_autocomplete = (
        "new-password"
        if register
        else "current-password"
    )

    password_placeholder = (
        "Create a strong password"
        if register
        else "Enter your password"
    )

    return f"""

        {name_field}

        <div class="rc-native-field">

            <label for="email">
                Email address
            </label>

            <input
                id="email"
                name="email"
                type="email"
                placeholder="name@example.com"
                autocomplete="email"
                maxlength="255"
                required
            >

        </div>

        <div class="rc-native-field">

            <label for="password">
                Password
            </label>

            <input
                id="password"
                name="password"
                type="password"
                placeholder="{password_placeholder}"
                autocomplete="{password_autocomplete}"
                maxlength="72"
                required
            >

        </div>

        {confirm_field}
    """


# Render authentication form heading
def get_form_details(mode):

    if mode == "register":

        return {
            "label": "GET STARTED",
            "title": "Build your future.",
            "subtitle": (
                "One account. A smarter approach "
                "to your career."
            ),
            "action": "/auth/register",
            "button": "Create my account ↗",
            "switch_label": "Already a member?",
            "switch_text": "Sign in instead",
            "switch_url": "/auth/login"
        }

    return {
        "label": "YOUR WORKSPACE",
        "title": "Welcome back.",
        "subtitle": (
            "Pick up where you left off "
            "on your career journey."
        ),
        "action": "/auth/login",
        "button": "Sign in ↗",
        "switch_label": "New to ResuCore?",
        "switch_text": "Create an account",
        "switch_url": "/auth/register"
    }


# Native HTML compatibility styles
GATEWAY_STYLES = """
    body {
        margin: 0;
        background: var(--rc-background);
        color: var(--rc-text);
        font-family: Inter, system-ui, -apple-system,
                     "Segoe UI", sans-serif;
        -webkit-font-smoothing: antialiased;
    }

    .rc-gateway-container {
        width: 100%;
        min-height: 100vh;
        max-width: 1400px;
        padding: 24px 32px;
        margin-inline: auto;
        display: flex;
        flex-direction: column;
    }

    .rc-gateway-grid {
        display: grid;
        grid-template-columns:
            minmax(0, 1fr)
            minmax(0, 1.05fr);
        gap: 32px;
        align-items: center;
        flex: 1;
        padding: 32px 0;
    }

    .rc-gateway-form {
        width: 100%;
        max-width: 430px;
        margin-inline: auto;
        padding: 12px 0;
        animation: rc-auth-enter 0.4s ease both;
    }

    .rc-gateway-form h1 {
        margin-top: 0;
    }

    .rc-native-form {
        display: flex;
        flex-direction: column;
        gap: 19px;
        margin-top: 26px;
    }

    .rc-native-field {
        display: flex;
        flex-direction: column;
        gap: 8px;
        min-width: 0;
    }

    .rc-native-field label {
        color: #263b32;
        font-size: 13px;
        font-weight: 600;
    }

    .rc-native-field input {
        width: 100%;
        min-height: 48px;
        padding: 12px 14px;
        border: 1px solid var(--rc-border);
        border-radius: 11px;
        background: var(--rc-surface);
        color: var(--rc-text);
        font: inherit;
        font-size: 14px;
        transition: border-color 0.2s ease,
                    box-shadow 0.2s ease;
    }

    .rc-native-field input::placeholder {
        color: #68776f;
    }

    .rc-native-field input:focus {
        border-color: #557568;
        outline: none;
        box-shadow: 0 0 0 3px rgba(85,117,104,0.10);
    }

    .rc-native-primary,
    .rc-native-secondary {
        display: flex;
        justify-content: center;
        align-items: center;
        width: 100%;
        min-height: 50px;
        border-radius: 10px;
        font: inherit;
        font-size: 14px;
        font-weight: 600;
        text-decoration: none;
        cursor: pointer;
        transition: background 0.2s ease,
                    border-color 0.2s ease;
    }

    .rc-native-primary {
        background: var(--rc-primary);
        border: 1px solid var(--rc-primary);
        color: white;
        margin-top: 6px;
    }

    .rc-native-primary:hover {
        background: var(--rc-primary-hover);
        border-color: var(--rc-primary-hover);
    }

    .rc-native-secondary {
        border: 1px solid var(--rc-border);
        background: white;
        color: var(--rc-primary);
        margin-top: 10px;
    }

    .rc-native-secondary:hover {
        background: #eaf0e8;
        border-color: #9aac9f;
    }

    .rc-native-primary:focus-visible,
    .rc-native-secondary:focus-visible {
        outline: 3px solid #76a44c;
        outline-offset: 3px;
    }

    .rc-native-switch {
        margin-top: 24px;
    }

    .rc-auth-notice {
        padding: 14px 16px;
        margin-top: 20px;
        border-radius: 10px;
        background: #FAF2DF;
        color: #72541F;
        font-size: 14px;
        line-height: 1.6;
    }

    .rc-auth-notice-success {
        background: #EAF4E6;
        color: #315A36;
    }

    .rc-gateway-form .rc-password-rules {
        margin-bottom: 0;
    }

    .rc-gateway-grid .rc-showcase {
        animation: rc-auth-enter 0.5s ease both;
    }

    @keyframes rc-auth-enter {
        from {
            opacity: 0;
            transform: translateY(10px);
        }

        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    @media (max-width: 1024px) {
        .rc-gateway-container {
            padding: 20px 24px;
        }

        .rc-gateway-grid {
            grid-template-columns: 1fr;
            gap: 24px;
        }

        .rc-gateway-form {
            max-width: 480px;
        }
    }

    @media (max-width: 600px) {
        .rc-gateway-container {
            padding: 16px;
        }

        .rc-gateway-grid {
            padding: 20px 0;
            gap: 20px;
        }

        .rc-gateway-form {
            max-width: 100%;
        }

        .rc-native-field input {
            font-size: 16px;
        }

        .rc-native-form {
            gap: 16px;
        }
    }

    @media (prefers-reduced-motion: reduce) {
        .rc-gateway-form,
        .rc-gateway-grid .rc-showcase {
            animation: none;
        }

        .rc-native-primary,
        .rc-native-secondary,
        .rc-native-field input {
            transition: none;
        }
    }
"""


# Render complete authentication document
def render_auth_document(
    csrf_token,
    mode="login",
    message="",
    app_url="/"
):

    register = mode == "register"

    logout = mode == "logout"

    details = get_form_details(mode)

    if logout:

        details = {
            "label": "ACCOUNT",
            "title": "Sign out?",
            "subtitle": (
                "End your current ResuCore session."
            ),
            "action": "/auth/logout",
            "button": "Confirm sign out",
            "switch_label": "Changed your mind?",
            "switch_text": "Return to workspace",
            "switch_url": app_url
        }

    fields = (
        ""
        if logout
        else render_form_fields(register)
    )

    notice = ""

    if message:

        success_class = (
            "rc-auth-notice-success"

            if message == "You have been signed out."

            else ""
        )

        notice = f"""
            <div
                class="rc-auth-notice {success_class}"
                role="status"
            >
                {escape(message)}
            </div>
        """

    stylesheet = load_auth_styles()

    return f"""
    <!DOCTYPE html>

    <html lang="en">

    <head>

        <meta charset="UTF-8">

        <meta
            name="viewport"
            content="width=device-width, initial-scale=1"
        >

        <title>ResuCore</title>

        <style>
            {stylesheet}
            {GATEWAY_STYLES}
        </style>

    </head>

    <body>

        <div class="rc-gateway-container">

            <header class="rc-header">

                <div class="rc-logo">

                    <div class="rc-logo-icon">R</div>

                    resucore<span>.</span>

                </div>

                <div class="rc-header-label">
                    CAREER INTELLIGENCE PLATFORM
                </div>

            </header>

            <main class="rc-gateway-grid">

                <section class="rc-gateway-form">

                    <div class="rc-form-heading">

                        <div class="rc-eyebrow">
                            {escape(details["label"])}
                        </div>

                        <h1 class="rc-form-title">
                            {escape(details["title"])}
                        </h1>

                        <div class="rc-form-subtitle">
                            {escape(details["subtitle"])}
                        </div>

                    </div>

                    {notice}

                    <form
                        class="rc-native-form"
                        method="post"
                        action="{escape(details["action"])}"
                    >

                        <input
                            type="hidden"
                            name="csrf_token"
                            value="{escape(csrf_token)}"
                        >

                        {fields}

                        <button
                            type="submit"
                            class="rc-native-primary"
                        >
                            {escape(details["button"])}
                        </button>

                    </form>

                    <div class="rc-native-switch">

                        <div class="rc-switch-label">
                            {escape(details["switch_label"])}
                        </div>

                        <a
                            class="rc-native-secondary"
                            href="{escape(details["switch_url"])}"
                        >
                            {escape(details["switch_text"])}
                        </a>

                    </div>

                </section>

                {render_brand_panel()}

            </main>

            <div class="rc-footer" role="contentinfo">

                <span>© 2026 ResuCore</span>

                <span>
                    Understand your resume.
                    Unlock your potential.
                </span>

            </div>

        </div>

    </body>

    </html>
    """