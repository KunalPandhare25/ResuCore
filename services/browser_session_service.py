import streamlit as st

import mysql.connector

from services.persistent_session_service import (
    restore_persistent_session,
    hash_session_token
)

from services.session_service import (
    start_session,
    clear_user_session
)

from utils.browser_auth_config import (
    BrowserAuthConfig
)


# Restore authenticated browser session
def refresh_browser_session():

    token = st.context.cookies.get(
        BrowserAuthConfig.SESSION_COOKIE
    )

    try:

        user = restore_persistent_session(
            token
        )

    except mysql.connector.Error:

        clear_user_session(
            st.session_state,
            message=(
                "Unable to verify your session. "
                "Please try again."
            )
        )

        return False

    if user is None:

        if st.session_state.get("user"):

            clear_user_session(

                st.session_state,

                message=(
                    "Your session is no longer valid. "
                    "Please sign in again."
                )
            )

        return False

    token_hash = hash_session_token(
        token
    )

    stored_user = st.session_state.get(
        "user"
    )

    stored_hash = st.session_state.get(
        "browser_session_hash"
    )

    if (
        not stored_user

        or stored_user["user_id"] != user["user_id"]

        or stored_hash != token_hash
    ):

        start_session(
            st.session_state,
            user
        )

        st.session_state[
            "browser_session_hash"
        ] = token_hash

    else:

        st.session_state["user"] = user

    return True