
from html import escape

import streamlit as st


# Render three comparison scores
def render_similarity_scores(result):

    lexical = result.get(
        "lexical_similarity",
        {}
    )

    semantic = result.get(
        "semantic_similarity",
        {}
    )

    metrics = [

        {
            "label": "Keyword match",
            "score": result.get("keyword_match"),
            "description": (
                "Recognized skill overlap"
            ),
            "number": "01"
        },

        {
            "label": "Lexical similarity",
            "score": lexical.get("score"),
            "description": (
                "TF-IDF weighted text overlap"
            ),
            "number": "02"
        },

        {
            "label": "Semantic similarity",
            "score": semantic.get("score"),
            "description": (
                "Contextual meaning comparison"
            ),
            "number": "03"
        }
    ]

    cards = []

    for item in metrics:

        score = item["score"]

        display = (

            "N/A"

            if score is None

            else f"{score:g}%"
        )

        progress = (
            score if score is not None else 0
        )

        cards.append(f"""
            <div class="rc-sim-card">

                <div class="rc-sim-number">
                    ENGINE / {item["number"]}
                </div>

                <div class="rc-sim-label">
                    {escape(item["label"])}
                </div>

                <div class="rc-sim-score">
                    {display}
                </div>

                <div class="rc-sim-track">

                    <div style="width:{progress}%">
                    </div>

                </div>

                <div class="rc-sim-description">
                    {escape(item["description"])}
                </div>

            </div>
        """)

    st.html(
        '<div class="rc-sim-grid">'
        + "".join(cards)
        + "</div>"
    )

    st.caption(
        "Each engine measures a different aspect "
        "of resume-to-job similarity."
    )


# Render weighted lexical terms
def render_weighted_terms(
    terms,
    variant="shared"
):

    if not terms:

        st.caption(
            "No relevant terms detected."
        )

        return

    rows = []

    maximum = max(
        item["weight"]
        for item in terms
    )

    for item in terms:

        percentage = (

            item["weight"] / maximum * 100

            if maximum > 0

            else 0
        )

        rows.append(f"""
            <div class="rc-sim-term">

                <div class="rc-sim-term-label">

                    <strong>
                        {escape(item["term"])}
                    </strong>

                    <span>
                        {item["weight"]:.4f}
                    </span>

                </div>

                <div class="rc-sim-term-track">

                    <div class="rc-sim-term-{variant}"
                         style="width:{percentage}%">
                    </div>

                </div>

            </div>
        """)

    st.html(
        '<div class="rc-sim-term-card">'
        + "".join(rows)
        + "</div>"
    )


# Render lexical comparison details
def render_lexical_details(result):

    lexical = result.get(
        "lexical_similarity",
        {}
    )

    st.subheader("Lexical analysis")

    if not lexical.get("success"):

        st.info(
            lexical.get(
                "message",
                "Lexical analysis is unavailable."
            )
        )

        return

    left, middle, right = st.columns(3)

    with left:

        st.metric(
            "Cosine similarity",
            lexical["similarity"]
        )

    with middle:

        st.metric(
            "Vocabulary features",
            lexical["vocabulary_size"]
        )

    with right:

        st.metric(
            "Lexical score",
            f'{lexical["score"]:g}%'
        )

    st.markdown(
        "**Highest-contributing shared terms**"
    )

    st.caption(
        "Terms appearing in both documents "
        "that contribute to cosine similarity."
    )

    render_weighted_terms(
        lexical["shared_terms"]
    )

    st.markdown(
        "**Job-specific vocabulary**"
    )

    st.caption(
        "Weighted job terms not found in the "
        "resume's retained TF-IDF features. "
        "These are not necessarily required skills."
    )

    render_weighted_terms(
        lexical["job_specific_terms"],
        "job"
    )

    if lexical.get("text_truncated"):

        st.warning(
            "Long document text was limited "
            "before lexical comparison."
        )


# Render semantic analysis information
def render_semantic_details(result):

    semantic = result.get(
        "semantic_similarity",
        {}
    )

    st.subheader("Semantic analysis")

    if not semantic.get("success"):

        st.info(
            semantic.get(
                "message",
                "Semantic analysis is unavailable."
            )
        )

        return

    st.html(f"""
        <div class="rc-semantic-model">

            <div class="rc-semantic-label">
                LOCAL SEMANTIC ENGINE
            </div>

            <div class="rc-semantic-model-name">
                all-MiniLM-L6-v2
            </div>

            <div class="rc-semantic-description">
                Pretrained transformer model for
                contextual text comparison.
            </div>

            <div class="rc-semantic-status">
                Analysis completed
            </div>

        </div>
    """)

    left, middle, right = st.columns(3)

    with left:

        st.metric(
            "Embedding dimensions",
            semantic["embedding_dimensions"]
        )

    with middle:

        st.metric(
            "Resume chunks",
            semantic["resume_chunks"]
        )

    with right:

        st.metric(
            "Job description chunks",
            semantic["job_chunks"]
        )

    st.metric(
        "Raw cosine similarity",
        semantic["similarity"]
    )

    st.caption(
        "The semantic score compares document "
        "embeddings. It does not verify individual "
        "skills, experience or qualifications."
    )

    if semantic.get("text_truncated"):

        st.warning(
            "The maximum document processing limit "
            "was reached. Some text was not included."
        )


# Main similarity results
def render_similarity_results(result):

    st.subheader("Text and meaning intelligence")

    lexical_tab, semantic_tab = st.tabs([
        "TF-IDF analysis",
        "Semantic analysis"
    ])

    with lexical_tab:

        render_lexical_details(result)

    with semantic_tab:

        render_semantic_details(result)
