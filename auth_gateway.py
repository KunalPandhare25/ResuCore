import secrets
from pathlib import Path

import mysql.connector

from fastapi import (
    FastAPI,
    Form,
    Request
)

from fastapi.responses import (
    HTMLResponse,
    RedirectResponse,
    FileResponse
)

from services.auth_service import (
    login_user,
    register_user
)

from services.persistent_session_service import (
    create_persistent_session,
    restore_persistent_session,
    end_persistent_session,
    valid_session_token,
    SessionCreationError
)

from utils.browser_auth_config import (
    BrowserAuthConfig,
    validate_browser_auth_config
)


from utils.security_config import SecurityConfig

from components.gateway_auth_ui import (
    render_auth_document
)

validate_browser_auth_config()


app = FastAPI(
    title="ResuCore Authentication",
    docs_url=None,
    redoc_url=None,
    openapi_url=None
)


# Protect authentication responses
@app.middleware("http")
async def security_headers(request, call_next):

    response = await call_next(request)

    response.headers["Cache-Control"] = "no-store"

    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

    response.headers["X-Content-Type-Options"] = "nosniff"

    response.headers["Content-Security-Policy"] = (
        "default-src 'none'; "
        "style-src 'unsafe-inline'; "
        "img-src 'self'; "
        f"form-action 'self' {BrowserAuthConfig.APP_URL}; "
        "base-uri 'none'; "
        "frame-ancestors 'none'"
    )

    return response


# Set protected browser cookie
def set_browser_cookie(
    response,
    name,
    value,
    max_age
):

    response.set_cookie(

        key=name,

        value=value,

        max_age=max_age,

        httponly=True,

        secure=BrowserAuthConfig.COOKIE_SECURE,

        samesite="strict",

        path="/"
    )


# Remove browser cookie
def remove_browser_cookie(response, name):

    response.delete_cookie(

        key=name,

        path="/",

        secure=BrowserAuthConfig.COOKIE_SECURE,

        httponly=True,

        samesite="strict"
    )

# Validate form submission origin and CSRF token
def valid_form_request(request, csrf_token):

    origin = request.headers.get("origin")

    stored_token = request.cookies.get(
        BrowserAuthConfig.CSRF_COOKIE
    )

    return (

        origin == BrowserAuthConfig.AUTH_URL

        and valid_session_token(stored_token)

        and valid_session_token(csrf_token)

        and secrets.compare_digest(
            stored_token,
            csrf_token
        )
    )


# Render authentication page
def render_auth_form(
    mode="login",
    message=""
):

    csrf_token = secrets.token_urlsafe(32)

    html = render_auth_document(

        csrf_token=csrf_token,

        mode=mode,

        message=message,

        app_url=BrowserAuthConfig.APP_URL
    )

    response = HTMLResponse(html)

    set_browser_cookie(

        response,

        BrowserAuthConfig.CSRF_COOKIE,

        csrf_token,

        900
    )

    return response

# Issue authenticated browser session
def authenticated_response(request, user):

    token = create_persistent_session(user)

    previous_token = request.cookies.get(
        BrowserAuthConfig.SESSION_COOKIE
    )

    if valid_session_token(previous_token):

        end_persistent_session(
            previous_token
        )

    response = RedirectResponse(

        url=BrowserAuthConfig.APP_URL,

        status_code=303
    )

    set_browser_cookie(

        response,

        BrowserAuthConfig.SESSION_COOKIE,

        token,

        SecurityConfig.SESSION_MAX_LIFETIME
    )

    remove_browser_cookie(
        response,
        BrowserAuthConfig.CSRF_COOKIE
    )

    return response

# Serve application favicon
@app.get("/favicon.png")
def favicon():

    return FileResponse(
        Path(__file__).resolve().parent / "assets" / "favicon.png",
        media_type="image/png"
    )

# Application entry point
@app.get("/")
def index(request: Request):

    token = request.cookies.get(
        BrowserAuthConfig.SESSION_COOKIE
    )

    try:

        user = restore_persistent_session(token)

        if user:

            return RedirectResponse(
                url=BrowserAuthConfig.APP_URL,
                status_code=303
            )

    except mysql.connector.Error:

        return render_auth_form(
            message="Authentication service unavailable."
        )

    return RedirectResponse(
        url="/auth/login",
        status_code=303
    )


# Open login page
@app.get("/auth/login")
def login_page(signed_out: bool = False):

    response = render_auth_form(

        message=(
            "You have been signed out."
            if signed_out
            else ""
        )
    )

    return response


# Authenticate credentials
@app.post("/auth/login")
def login(

    request: Request,

    email: str = Form(""),

    password: str = Form(""),

    csrf_token: str = Form("")
):

    if not valid_form_request(
        request,
        csrf_token
    ):

        return render_auth_form(
            message="Request expired. Please try again."
        )

    success, message, user = login_user(

        email,

        password
    )

    if not success:

        return render_auth_form(
            message=message
        )

    try:

        return authenticated_response(
            request,
            user
        )

    except (
        mysql.connector.Error,
        SessionCreationError
    ):

        return render_auth_form(
            message=(
                "Unable to create session. "
                "Please try again."
            )
        )


# Open registration page
@app.get("/auth/register")
def register_page():

    return render_auth_form(
        mode="register"
    )


# Register account
@app.post("/auth/register")
def register(

    request: Request,

    full_name: str = Form(""),

    email: str = Form(""),

    password: str = Form(""),

    confirm_password: str = Form(""),

    csrf_token: str = Form("")
):

    if not valid_form_request(
        request,
        csrf_token
    ):

        return render_auth_form(

            mode="register",

            message="Request expired. Please try again."
        )

    success, message = register_user(

        full_name,

        email,

        password,

        confirm_password
    )

    if not success:

        return render_auth_form(

            mode="register",

            message=message
        )

    login_success, _, user = login_user(

        email,

        password
    )

    if not login_success:

        return render_auth_form(
            message="Account created. Please sign in."
        )

    try:

        return authenticated_response(
            request,
            user
        )

    except (
        mysql.connector.Error,
        SessionCreationError
    ):

        return render_auth_form(
            message=(
                "Account created. Please sign in again."
            )
        )


# Display logout confirmation
@app.get("/auth/logout")
def logout_page():

    return render_auth_form(
        mode="logout"
    )


# Revoke persistent session and clear cookies
@app.post("/auth/logout")
def logout(

    request: Request,

    csrf_token: str = Form("")
):

    if not valid_form_request(
        request,
        csrf_token
    ):

        return render_auth_form(

            mode="logout",

            message="Request expired. Please try again."
        )

    token = request.cookies.get(
        BrowserAuthConfig.SESSION_COOKIE
    )

    try:

        if valid_session_token(token):

            end_persistent_session(token)

    except mysql.connector.Error:

        return render_auth_form(

            mode="logout",

            message=(
                "Unable to terminate session. "
                "Please try again."
            )
        )

    response = RedirectResponse(

        url="/auth/login?signed_out=true",

        status_code=303
    )

    remove_browser_cookie(
        response,
        BrowserAuthConfig.SESSION_COOKIE
    )

    remove_browser_cookie(
        response,
        BrowserAuthConfig.CSRF_COOKIE
    )

    return response