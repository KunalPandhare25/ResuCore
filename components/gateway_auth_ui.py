from html import escape


# Gateway-only styles, isolated from the Streamlit dashboard.
GATEWAY_STYLES = """
    *, *::before, *::after { box-sizing: border-box; }

    :root {
        color-scheme: light;
        --rc-bg: #F5F7F4;
        --rc-surface: #FFFFFF;
        --rc-text: #192C27;
        --rc-muted: #52665B;
        --rc-border: #D5DFD7;
        --rc-soft: #EDF3ED;
        --rc-action: #192C27;
        --rc-action-hover: #30483E;
        --rc-action-text: #FFFFFF;
        --rc-link: #315C48;
        --rc-focus: #477460;
        --rc-notice: #FAF2DF;
        --rc-notice-text: #735118;
        --rc-success: #EAF4E6;
        --rc-success-text: #315A36;
        --rc-shadow: rgba(25, 44, 39, .07);
    }

    @media (prefers-color-scheme: dark) {
        :root {
            color-scheme: dark;
            --rc-bg: #111916;
            --rc-surface: #1C2823;
            --rc-text: #F1F5F3;
            --rc-muted: #A3B5AA;
            --rc-border: #40534A;
            --rc-soft: #25352D;
            --rc-action: #D8FFAB;
            --rc-action-hover: #C9EE9E;
            --rc-action-text: #192C27;
            --rc-link: #D8FFAB;
            --rc-focus: #92C58A;
            --rc-notice: #3B3221;
            --rc-notice-text: #F3CB72;
            --rc-success: #203A29;
            --rc-success-text: #BCE9AF;
            --rc-shadow: rgba(0, 0, 0, .22);
        }
    }

    body {
        margin: 0;
        background: var(--rc-bg);
        color: var(--rc-text);
        font-family: Inter, system-ui, -apple-system, "Segoe UI", sans-serif;
        font-size: 14px;
        line-height: 1.55;
        -webkit-font-smoothing: antialiased;
    }

    .rc-gateway-container {
        width: min(100%, 1280px);
        min-height: 100vh;
        min-height: 100svh;
        padding: 0 40px;
        margin: auto;
        display: flex;
        flex-direction: column;
    }

    .rc-header {
        display: flex;
        align-items: center;
        gap: 24px;
        justify-content: space-between;
        padding: 18px 0;
        border-bottom: 1px solid var(--rc-border);
    }

    .rc-logo {
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 24px;
        letter-spacing: -1.15px;
        line-height: 1;
        font-weight: 800;
    }

    .rc-logo-icon {
        width: 38px;
        height: 38px;
        display: grid;
        place-items: center;
        background: #192C27;
        border: 1px solid #42604F;
        border-radius: 11px;
        color: #D8FFAB;
        font-size: 23px;
        letter-spacing: -1px;
    }

    .rc-logo span { color: var(--rc-link); }

    .rc-header-label {
        font-size: 12px;
        color: var(--rc-muted);
        font-weight: 550;
    }

    .rc-gateway-grid {
        display: grid;
        grid-template-columns: minmax(0, .94fr) minmax(0, 1.06fr);
        gap: clamp(20px, 3.8vw, 48px);
        align-items: center;
        flex: 1;
        padding: 28px 0;
    }

    .rc-gateway-form {
        width: min(100%, 448px);
        margin: auto;
        padding: clamp(20px, 3vw, 34px);
        background: var(--rc-surface);
        border: 1px solid var(--rc-border);
        border-radius: 22px;
        box-shadow: 0 12px 42px var(--rc-shadow);
        animation: rc-auth-enter .35s ease-out both;
    }

    .rc-form-heading h1 {
        font-size: clamp(30px, 3vw, 39px);
        line-height: 1.13;
        letter-spacing: -1.8px;
        margin: 0 0 8px;
        font-weight: 760;
        overflow-wrap: anywhere;
    }

    .rc-form-subtitle {
        margin: 0;
        color: var(--rc-muted);
        font-size: 14px;
        line-height: 1.5;
    }

    .rc-native-form {
        display: flex;
        flex-direction: column;
        gap: 13px;
        margin-top: 23px;
    }

    .rc-native-field {
        display: flex;
        flex-direction: column;
        gap: 5px;
        min-width: 0;
    }

    .rc-native-field label {
        color: var(--rc-text);
        font-size: 13px;
        line-height: 1.4;
        font-weight: 650;
    }

    .rc-native-field input {
        display: block;
        width: 100%;
        min-height: 45px;
        border: 1px solid var(--rc-border);
        border-radius: 9px;
        background: var(--rc-bg);
        color: var(--rc-text);
        padding: 11px 13px;
        font: inherit;
        font-size: 14px;
        transition: border-color .16s ease, box-shadow .16s ease;
    }

    .rc-native-field input::placeholder {
        opacity: 1;
        color: var(--rc-muted);
    }

    .rc-native-field input:hover { border-color: var(--rc-focus); }

    .rc-native-field input:focus {
        outline: 2px solid var(--rc-focus);
        outline-offset: 2px;
        border-color: var(--rc-focus);
    }

    .rc-password-rules {
        margin: 0;
        padding: 11px 13px;
        border: 1px solid var(--rc-border);
        background: var(--rc-soft);
        border-radius: 10px;
        color: var(--rc-muted);
    }

    .rc-password-heading {
        margin: 0 0 5px;
        color: var(--rc-text);
        font-weight: 650;
        font-size: 12px;
    }

    .rc-password-list {
        padding-left: 14px;
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        column-gap: 14px;
        row-gap: 2px;
        margin: 0;
        font-size: 11.5px;
        line-height: 1.5;
    }

    .rc-native-primary {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 10px;
        width: 100%;
        min-height: 46px;
        margin-top: 4px;
        padding: 11px 14px;
        border: 1px solid var(--rc-action);
        border-radius: 10px;
        background: var(--rc-action);
        color: var(--rc-action-text);
        font: inherit;
        font-weight: 690;
        cursor: pointer;
        transition: background .17s ease, transform .17s ease;
    }

    .rc-native-primary:hover {
        background: var(--rc-action-hover);
        border-color: var(--rc-action-hover);
        transform: translateY(-1px);
    }

    .rc-native-primary:active { transform: translateY(0); }

    .rc-native-switch {
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        align-items: center;
        gap: 5px 8px;
        text-align: center;
        margin-top: 19px;
        padding-top: 16px;
        border-top: 1px solid var(--rc-border);
        color: var(--rc-muted);
        font-size: 13px;
    }

    .rc-native-secondary {
        color: var(--rc-link);
        font-weight: 700;
        text-decoration: underline;
        text-underline-offset: 3px;
        padding-block: 5px;
    }

    .rc-native-secondary:hover { color: var(--rc-text); }

    a:focus-visible, button:focus-visible {
        outline: 2px solid var(--rc-focus);
        outline-offset: 4px;
    }

    .rc-auth-notice {
        padding: 11px 13px;
        margin-top: 15px;
        border-radius: 9px;
        background: var(--rc-notice);
        color: var(--rc-notice-text);
        font-size: 13px;
        overflow-wrap: anywhere;
    }

    .rc-auth-notice-success {
        background: var(--rc-success);
        color: var(--rc-success-text);
    }

    /* Career intelligence illustration */
    .rc-showcase {
        position: relative;
        isolation: isolate;
        overflow: hidden;
        min-width: 0;
        align-self: stretch;
        display: flex;
        flex-direction: column;
        justify-content: center;
        gap: 25px;
        padding: clamp(24px, 4vw, 46px);
        border: 1px solid #314B3F;
        border-radius: 26px;
        color: #F3F7F4;
        background: radial-gradient(ellipse at 95% 0%, #365742 0%, transparent 52%),
                    linear-gradient(145deg, #192C27 0%, #13241F 100%);
        animation: rc-auth-enter .45s ease-out both;
    }

    .rc-showcase::before {
        content: "";
        position: absolute;
        z-index: -1;
        inset: 0;
        background-image: linear-gradient(rgba(216, 255, 171, .035) 1px, transparent 1px),
                          linear-gradient(90deg, rgba(216, 255, 171, .035) 1px, transparent 1px);
        background-size: 36px 36px;
        mask-image: linear-gradient(to bottom left, #000, transparent 62%);
        pointer-events: none;
    }

    .rc-showcase-title {
        font-size: clamp(31px, 3.5vw, 48px);
        font-weight: 740;
        line-height: 1.07;
        letter-spacing: -2px;
        margin: 0 0 12px;
        max-width: 11em;
    }

    .rc-showcase-title span { color: #D8FFAB; }
    .rc-showcase-description { color: #BBD1C3; margin: 0; max-width: 37ch; }

    .rc-analysis-card {
        border: 1px solid #466151;
        background: #233C31;
        border-radius: 18px;
        padding: 20px;
        box-shadow: 0 16px 36px rgba(0,0,0,.13);
        min-width: 0;
    }

    .rc-analysis-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        margin-bottom: 18px;
    }

    .rc-analysis-title {
        font-size: 15px;
        font-weight: 700;
        margin: 0;
    }

    .rc-analysis-caption {
        display: inline-block;
        font-size: 11px;
        color: #D8FFAB;
        background: #304D3D;
        border-radius: 6px;
        padding: 4px 7px;
        white-space: nowrap;
    }

    .rc-analysis-body {
        display: grid;
        grid-template-columns: minmax(100px, .7fr) minmax(0, 1.3fr);
        align-items: center;
        gap: 20px;
    }

    .rc-score-ring {
        display: grid;
        place-items: center;
        width: min(100%, 125px);
        aspect-ratio: 1;
        border-radius: 50%;
        background: conic-gradient(#D8FFAB 86%, #456353 0);
        padding: 8px;
        margin: auto;
    }

    .rc-score-center {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        width: 100%;
        height: 100%;
        border-radius: 50%;
        background: #233C31;
    }

    .rc-score-center strong {
        font-size: 35px;
        font-weight: 750;
        line-height: 1;
        letter-spacing: -1.5px;
    }

    .rc-score-center small { color: #BBD1C3; font-size: 10px; margin-top: 5px; }

    .rc-skill-bars {
        display: grid;
        gap: 12px;
        min-width: 0;
    }

    .rc-bar-label {
        display: flex;
        justify-content: space-between;
        gap: 7px;
        font-size: 12px;
        color: #E4EFE7;
        margin-bottom: 5px;
    }

    .rc-bar-track {
        height: 6px;
        border-radius: 8px;
        overflow: hidden;
        background: #456353;
    }

    .rc-bar-track div {
        height: 100%;
        border-radius: 8px;
        background: #D8FFAB;
    }

    .rc-feature-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 11px;
    }

    .rc-feature {
        min-width: 0;
        padding: 14px;
        border: 1px solid #395447;
        border-radius: 13px;
        background: #20392E;
    }

    .rc-feature strong { display: block; font-size: 13px; color: #F1F5F3; }
    .rc-feature small { display: block; color: #BBD1C3; margin-top: 4px; font-size: 12px; }
    .rc-feature-icon { color: #D8FFAB; font-size: 18px; margin-bottom: 6px; }

    .rc-footer {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 8px;
        border-top: 1px solid var(--rc-border);
        color: var(--rc-muted);
        padding: 13px 0 16px;
        font-size: 12px;
    }

    @keyframes rc-auth-enter {
        from { opacity: 0; transform: translateY(8px); }
        to { opacity: 1; transform: translateY(0); }
    }

    @media (min-width: 900px) and (max-height: 820px) {
        .rc-header { padding: 12px 0; }
        .rc-gateway-grid { padding: 18px 0; }
        .rc-gateway-form { padding: 24px; }
        .rc-native-form { margin-top: 17px; gap: 10px; }
        .rc-native-switch { margin-top: 14px; padding-top: 10px; }
        .rc-showcase { gap: 19px; }
    }

    @media (max-width: 899px) {
        .rc-gateway-container { max-width: 640px; padding: 0 22px; }
        .rc-gateway-grid { grid-template-columns: minmax(0, 1fr); gap: 20px; }
        .rc-gateway-form { width: 100%; }
        .rc-showcase { min-height: initial; }
        .rc-showcase-title { max-width: none; }
    }

    @media (max-width: 480px) {
        .rc-gateway-container { padding: 0 14px; }
        .rc-header { padding: 13px 0; gap: 8px; }
        .rc-header-label { font-size: 11px; text-align: right; }
        .rc-gateway-grid { padding: 18px 0; }
        .rc-gateway-form { padding: 19px; border-radius: 17px; }
        .rc-native-field input { font-size: 16px; }
        .rc-showcase { padding: 20px; border-radius: 18px; }
        .rc-analysis-card { padding: 14px; }
        .rc-analysis-body { grid-template-columns: minmax(78px, .7fr) minmax(0, 1.3fr); gap: 12px; }
        .rc-score-ring { padding: 6px; }
        .rc-score-center strong { font-size: 28px; }
        .rc-analysis-header { flex-wrap: wrap; }
        .rc-feature { padding: 11px; }
        .rc-feature-grid { gap: 8px; }
    }

    @media (max-width: 340px) {
        .rc-header-label { display: none; }
        .rc-password-list, .rc-analysis-body, .rc-feature-grid { grid-template-columns: 1fr; }
        .rc-score-ring { width: 110px; }
    }

    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after {
            animation: none !important;
            transition: none !important;
            scroll-behavior: auto !important;
        }
    }

    /* Balanced desktop authentication layout */

    @media (min-width: 900px) {

        .rc-gateway-container {
            width: min(100%, 1220px);
        }

        .rc-gateway-grid {
            grid-template-columns: minmax(0, .9fr)
                                minmax(0, 1.1fr);
            align-items: stretch;
            align-content: center;
            gap: 28px;
            padding: 28px 0;
        }

        .rc-gateway-form {
            width: 100%;
            margin: 0;
            padding: clamp(28px, 3.2vw, 44px);
            display: flex;
            flex-direction: column;
            justify-content: center;
            border-radius: 24px;
        }

        .rc-form-heading h1 {
            font-size: clamp(32px, 3vw, 42px);
        }

        .rc-native-form {
            gap: 16px;
            margin-top: 26px;
        }

        .rc-native-field input {
            min-height: 48px;
            border-radius: 10px;
        }

        .rc-native-primary {
            min-height: 49px;
            margin-top: 6px;
        }

        .rc-showcase {
            padding: clamp(28px, 3vw, 40px);
            gap: 20px;
            border-radius: 24px;
        }

        .rc-showcase-title {
            font-size: clamp(34px, 3.2vw, 44px);
            max-width: none;
        }

        .rc-showcase-description {
            max-width: 48ch;
        }

        .rc-score-ring {
            width: min(100%, 112px);
        }

        .rc-analysis-card {
            padding: 18px;
        }

        .rc-feature {
            padding: 16px;
        }
    }

    /* Compact laptop layout */

    @media (min-width: 900px) and (max-height: 820px) {

        .rc-gateway-grid {
            padding: 18px 0;
        }

        .rc-gateway-form {
            padding: 26px 32px;
        }

        .rc-native-form {
            gap: 11px;
            margin-top: 20px;
        }

        .rc-showcase {
            padding: 28px;
            gap: 16px;
        }

        .rc-native-switch {
            margin-top: 14px;
            padding-top: 12px;
        }
    }
"""


# Return the isolated authentication stylesheet.
def load_auth_styles():
    return GATEWAY_STYLES


# Render an illustrative preview of the product.
def render_brand_panel():
    return """
        <aside class="rc-showcase" aria-label="ResuCore career intelligence preview">
            <div>
                <h2 class="rc-showcase-title">
                    Potential meets <span>possibility.</span>
                </h2>
                <p class="rc-showcase-description">
                    Analyze your resume, discover career opportunities
                    and prepare for your next interview.
                </p>
            </div>

            <div class="rc-analysis-card">
                <div class="rc-analysis-header">
                    <h3 class="rc-analysis-title">Resume intelligence</h3>
                    <span class="rc-analysis-caption">Illustrative analysis</span>
                </div>

                <div class="rc-analysis-body">
                    <div class="rc-score-ring">
                        <div class="rc-score-center">
                            <strong>86</strong>
                            <small>ATS score</small>
                        </div>
                    </div>

                    <div class="rc-skill-bars">
                        <div>
                            <div class="rc-bar-label"><span>Structure</span><span>92%</span></div>
                            <div class="rc-bar-track" aria-hidden="true"><div style="width:92%"></div></div>
                        </div>
                        <div>
                            <div class="rc-bar-label"><span>Skills</span><span>78%</span></div>
                            <div class="rc-bar-track" aria-hidden="true"><div style="width:78%"></div></div>
                        </div>
                        <div>
                            <div class="rc-bar-label"><span>Readability</span><span>88%</span></div>
                            <div class="rc-bar-track" aria-hidden="true"><div style="width:88%"></div></div>
                        </div>
                    </div>
                </div>
            </div>

            <div class="rc-feature-grid">
                <div class="rc-feature">
                    <div class="rc-feature-icon" aria-hidden="true">◎</div>
                    <strong>Job matching</strong>
                    <small>Find gaps between your skills and target roles.</small>
                </div>
                <div class="rc-feature">
                    <div class="rc-feature-icon" aria-hidden="true">↗</div>
                    <strong>Mock interviews</strong>
                    <small>Practice questions and track your progress.</small>
                </div>
            </div>
        </aside>
    """


# Display password policy without implying it has been satisfied.
def render_password_requirements():
    return """
        <div class="rc-password-rules" id="password_requirements">
            <p class="rc-password-heading">Password requirements</p>
            <ul class="rc-password-list">
                <li>At least 8 characters</li>
                <li>Uppercase letter</li>
                <li>Lowercase letter</li>
                <li>Number</li>
                <li>Special character</li>
                <li>At most 72 UTF-8 bytes</li>
            </ul>
        </div>
    """


# Keep input names compatible with auth_gateway.py.
def render_form_fields(register=False):
    name_field = """
        <div class="rc-native-field">
            <label for="full_name">Full name</label>
            <input id="full_name" name="full_name" type="text"
                   placeholder="Enter your name" autocomplete="name"
                   maxlength="100" required>
        </div>
    """ if register else ""

    confirm_field = """
        <div class="rc-native-field">
            <label for="confirm_password">Confirm password</label>
            <input id="confirm_password" name="confirm_password" type="password"
                   placeholder="Repeat your password" autocomplete="new-password"
                   maxlength="72" minlength="8" required>
        </div>
    """ if register else ""

    password_autocomplete = "new-password" if register else "current-password"
    password_placeholder = "Create a strong password" if register else "Enter your password"
    password_attributes = 'minlength="8" aria-describedby="password_requirements"' if register else ""
    requirements = render_password_requirements() if register else ""

    return f"""
        {name_field}

        <div class="rc-native-field">
            <label for="email">Email address</label>
            <input id="email" name="email" type="email"
                   placeholder="name@example.com" autocomplete="email"
                   maxlength="255" required>
        </div>

        <div class="rc-native-field">
            <label for="password">Password</label>
            <input id="password" name="password" type="password"
                   placeholder="{password_placeholder}" autocomplete="{password_autocomplete}"
                   maxlength="72" {password_attributes} required>
        </div>

        {confirm_field}
        {requirements}
    """


# Authentication destinations and copy.
def get_form_details(mode):
    if mode == "register":
        return {
            "label": "Get started",
            "title": "Build your future.",
            "subtitle": "Create your ResuCore account.",
            "action": "/auth/register",
            "button": "Create my account ↗",
            "switch_label": "Already a member?",
            "switch_text": "Sign in",
            "switch_url": "/auth/login"
        }

    return {
        "label": "Your workspace",
        "title": "Welcome back.",
        "subtitle": "Sign in to continue your career journey.",
        "action": "/auth/login",
        "button": "Sign in ↗",
        "switch_label": "New to ResuCore?",
        "switch_text": "Create an account",
        "switch_url": "/auth/register"
    }


# Preserve the existing gateway API and CSRF field.
def render_auth_document(
    csrf_token,
    mode="login",
    message="",
    app_url="/"
):
    logout = mode == "logout"
    details = get_form_details(mode)

    if logout:
        details = {
            "label": "Account",
            "title": "Sign out?",
            "subtitle": "End your current ResuCore session.",
            "action": "/auth/logout",
            "button": "Confirm sign out",
            "switch_label": "Changed your mind?",
            "switch_text": "Return to workspace",
            "switch_url": app_url
        }

    fields = "" if logout else render_form_fields(mode == "register")
    notice = ""

    if message:
        success_class = (
            "rc-auth-notice-success"
            if message == "You have been signed out."
            else ""
        )

        notice = f"""
            <div class="rc-auth-notice {success_class}" role="status">
                {escape(message)}
            </div>
        """

    stylesheet = load_auth_styles()

    return f"""<!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <meta name="color-scheme" content="light dark">
        <link rel="icon" type="image/png" href="/favicon.png">
        <title>{escape(details["title"])} | ResuCore</title>
        <style>{stylesheet}</style>
    </head>
    <body>
        <div class="rc-gateway-container">
            <header class="rc-header">
                <div class="rc-logo">
                    <div class="rc-logo-icon" aria-hidden="true">R</div>
                    <div>resucore<span>.</span></div>
                </div>
                <div class="rc-header-label">Career intelligence</div>
            </header>

            <main class="rc-gateway-grid">
                <section class="rc-gateway-form" aria-labelledby="auth_title">
                    <div class="rc-form-heading">
                        <h1 id="auth_title" class="rc-form-title">
                            {escape(details["title"])}
                        </h1>
                        <p class="rc-form-subtitle">
                            {escape(details["subtitle"])}
                        </p>
                    </div>

                    {notice}

                    <form class="rc-native-form" method="post"
                          action="{escape(details["action"])}">
                        <input type="hidden" name="csrf_token"
                               value="{escape(csrf_token)}">

                        {fields}

                        <button type="submit" class="rc-native-primary">
                            {escape(details["button"])}
                        </button>
                    </form>

                    <div class="rc-native-switch">
                        <span class="rc-switch-label">
                            {escape(details["switch_label"])}
                        </span>
                        <a class="rc-native-secondary"
                           href="{escape(details["switch_url"])}">
                            {escape(details["switch_text"])}
                        </a>
                    </div>
                </section>

                {render_brand_panel()}
            </main>

            <footer class="rc-footer">
                <span>© 2026 ResuCore</span>
                <span>Career intelligence platform</span>
            </footer>
        </div>
    </body>
    </html>
    """
