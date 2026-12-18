import streamlit as st


LIGHT_THEME = {
    "background": "#F5F7F4",
    "surface": "#FFFFFF",
    "surface-soft": "#EDF3ED",
    "text": "#192C27",
    "muted": "#68776F",
    "border": "#DCE4DF",
    "track": "#DDE8DE",
    "green": "#477460",
    "success-surface": "#EAF4E6",
    "warning-surface": "#FAF2DF",
    "error-surface": "#FFF0F0",
    "shadow": "rgba(25,44,39,0.08)",
    "action": "#192C27",
    "action-hover": "#30483E",
    "action-text": "#FFFFFF",
    "warning": "#946200",
    "error": "#B42335",
}


DARK_THEME = {
    "background": "#111916",
    "surface": "#1C2823",
    "surface-soft": "#25352D",
    "text": "#F1F5F3",
    "muted": "#A3B5AA",
    "border": "#304038",
    "track": "#30443A",
    "green": "#92C58A",
    "success-surface": "#203A29",
    "warning-surface": "#3B3221",
    "error-surface": "#392327",
    "shadow": "rgba(0,0,0,0.25)",
    "action": "#D8FFAB",
    "action-hover": "#C9EE9E",
    "action-text": "#192C27",
    "warning": "#F3CB72",
    "error": "#FF8995",
}


# Retrieve selected application theme
def get_active_theme():

    mode = st.session_state.get(
        "rc_theme_mode",
        "light"
    )

    return mode if mode in {
        "light",
        "dark"
    } else "light"


# Update theme preference
def update_theme():

    mode = st.session_state[
        "rc_theme_selector"
    ]

    if mode not in {"light", "dark"}:
        return

    st.session_state["rc_theme_mode"] = mode

    st.query_params["theme"] = mode


# Display theme selector
def render_theme_selector():

    if "rc_theme_selector" not in st.session_state:

        st.session_state["rc_theme_selector"] = (
            get_active_theme()
        )

    st.radio(
        "Appearance",
        options=["light", "dark"],
        format_func=lambda mode: (
            "☀ Light" if mode == "light" else "☾ Dark"
        ),
        horizontal=True,
        key="rc_theme_selector",
        on_change=update_theme
    )


# Apply shared CSS variables
def apply_theme():

    mode = get_active_theme()

    palette = (
        DARK_THEME
        if mode == "dark"
        else LIGHT_THEME
    )

    variables = "\n".join(
        f"--rc-{key}: {value};"
        for key, value in palette.items()
    )

    st.html(f"""
        <style>
            :root {{

                {variables}

                --rc-brand: #192C27;
                --rc-accent: #D8FFAB;

            }}
        </style>
    """)