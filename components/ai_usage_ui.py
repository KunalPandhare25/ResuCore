import streamlit as st

from services.ai_usage_service import (
    fetch_ai_usage
)


# Render AI usage statistics
def render_ai_usage(user_id):

    response = fetch_ai_usage(
        user_id
    )

    if not response["success"]:

        st.warning(
            response["message"]
        )

        return

    stats = response["statistics"]

    used = stats["daily_requests"]

    limit = stats["daily_limit"]

    remaining = stats["remaining_requests"]

    percentage = min(
        100,
        used / limit * 100
    ) if limit else 100

    st.html(f"""
        <div class="rc-ai-usage-hero">

            <div class="rc-ai-usage-label">
                RESUCORE / AI USAGE
            </div>

            <div class="rc-ai-usage-top">

                <div>

                    <strong>
                        Your AI workspace
                    </strong>

                    <p>
                        Manage your daily
                        generation allowance.
                    </p>

                </div>

                <div class="rc-ai-usage-remaining">
                    {remaining} left
                </div>

            </div>

            <div class="rc-ai-usage-track">

                <div style="width:{percentage}%">
                </div>

            </div>

            <div class="rc-ai-usage-footer">
                {used} of {limit} requests used
            </div>

        </div>
    """)

    st.caption(
        "Daily allowance resets at midnight UTC "
        "(5:30 AM IST). Failed attempts also "
        "count toward the daily limit."
    )

    tokens = stats["total_tokens"]

    token_display = (
        f"{tokens:,}"
        if tokens is not None
        else "N/A"
    )

    with st.container(
        key="ai_usage_metrics"
    ):

        first, second, third, fourth = (
            st.columns(4)
        )

        with first:

            st.metric(
                "Total requests",
                stats["total_requests"]
            )

        with second:

            st.metric(
                "Successful generations",
                stats["successful_requests"]
            )

        with third:

            st.metric(
                "Reported tokens",
                token_display
            )

        with fourth:

            st.metric(
                "Saved AI results",
                stats["saved_generations"]
            )

    st.caption(
        f'Token metadata available for '
        f'{stats["measured_requests"]} of '
        f'{stats["total_requests"]} requests.'
    )

    if remaining == 0:

        st.info(
            "Your daily AI request allowance "
            "has been used."
        )