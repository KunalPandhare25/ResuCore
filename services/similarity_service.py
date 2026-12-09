
import re

from sklearn.feature_extraction.text import (
    TfidfVectorizer
)

from sklearn.metrics.pairwise import (
    cosine_similarity
)


SIMILARITY_VERSION = "1.0"

MAX_TEXT_LENGTH = 100000


# Prepare text for similarity comparison
def prepare_similarity_text(text):

    if not isinstance(text, str):
        return ""

    text = text[:MAX_TEXT_LENGTH]

    text = text.lower()

    text = re.sub(
        r"\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b",
        " ",
        text
    )

    text = re.sub(
        r"(?:https?://|www\.)\S+",
        " ",
        text
    )

    text = re.sub(
        r"(?<!\w)\+?\d[\d(). -]{7,}\d(?!\w)",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# Create TF-IDF vectorizer
def create_vectorizer():

    return TfidfVectorizer(
        lowercase=True,
        stop_words="english",
        ngram_range=(1, 2),
        max_features=10000,
        sublinear_tf=False,
        norm="l2",
        token_pattern=r"(?u)\b\w[\w.+#-]*"
    )


# Identify important shared terms
def extract_shared_terms(
    matrix,
    feature_names,
    limit=15
):

    resume_vector = matrix[0]

    job_vector = matrix[1]

    shared = resume_vector.multiply(
        job_vector
    ).tocoo()

    terms = [

        {
            "term": str(feature_names[index]),
            "weight": round(float(weight), 6)
        }

        for index, weight in zip(
            shared.col,
            shared.data
        )

        if weight > 0
    ]

    terms.sort(
        key=lambda item: (
            -item["weight"],
            item["term"]
        )
    )

    return terms[:limit]


# Identify terms only detected in job description
def extract_job_specific_terms(
    matrix,
    feature_names,
    limit=15
):

    resume_indices = set(
        matrix[0].indices
    )

    job_vector = matrix[1].tocoo()

    terms = [

        {
            "term": str(feature_names[index]),
            "weight": round(float(weight), 6)
        }

        for index, weight in zip(
            job_vector.col,
            job_vector.data
        )

        if index not in resume_indices
        and weight > 0
    ]

    terms.sort(
        key=lambda item: (
            -item["weight"],
            item["term"]
        )
    )

    return terms[:limit]


# Calculate lexical similarity
def calculate_text_similarity(
    resume_text,
    job_text
):

    resume = prepare_similarity_text(
        resume_text
    )

    job = prepare_similarity_text(
        job_text
    )

    if not resume or not job:

        return {
            "success": False,
            "score": None,
            "message": (
                "Both resume and job text are required."
            )
        }

    try:

        vectorizer = create_vectorizer()

        matrix = vectorizer.fit_transform([
            resume,
            job
        ])

        if matrix[0].nnz == 0 or matrix[1].nnz == 0:

            return {
                "success": False,
                "score": None,
                "message": (
                    "Insufficient meaningful text "
                    "for lexical comparison."
                )
            }

        feature_names = (
            vectorizer.get_feature_names_out()
        )

        similarity = float(
            cosine_similarity(
                matrix[0],
                matrix[1]
            )[0][0]
        )

        similarity = max(
            0.0,
            min(1.0, similarity)
        )

        shared_terms = extract_shared_terms(
            matrix,
            feature_names
        )

        job_terms = extract_job_specific_terms(
            matrix,
            feature_names
        )

        return {
            "success": True,
            "version": SIMILARITY_VERSION,
            "method": "TF-IDF and cosine similarity",
            "score": round(similarity * 100, 2),
            "similarity": round(similarity, 6),
            "vocabulary_size": len(feature_names),
            "resume_word_count": len(resume.split()),
            "job_word_count": len(job.split()),
            "shared_terms": shared_terms,
            "job_specific_terms": job_terms,
            "text_truncated": (
                len(resume_text) > MAX_TEXT_LENGTH
                or len(job_text) > MAX_TEXT_LENGTH
            ),
            "message": (
                "Lexical similarity calculated."
            )
        }

    except ValueError:

        return {
            "success": False,
            "score": None,
            "message": (
                "Insufficient meaningful text "
                "for lexical comparison."
            )
        }
