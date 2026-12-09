
import logging

from functools import lru_cache
from threading import Lock

import numpy as np

from sklearn.metrics.pairwise import (
    cosine_similarity
)

from services.similarity_service import (
    prepare_similarity_text
)


MODEL_NAME = (
    "sentence-transformers/all-MiniLM-L6-v2"
)

SEMANTIC_VERSION = "1.0"

MAX_CHUNKS = 64

CHUNK_OVERLAP = 24

MODEL_LOCK = Lock()

LOGGER = logging.getLogger(__name__)


# Load and cache semantic model
@lru_cache(maxsize=1)
def load_semantic_model():

    from sentence_transformers import (
        SentenceTransformer
    )

    return SentenceTransformer(
        MODEL_NAME,
        device="cpu"
    )


# Split text into overlapping token chunks
def create_text_chunks(text, model):

    tokenizer = model.tokenizer

    token_ids = tokenizer.encode(
        text,
        add_special_tokens=False,
        truncation=False,
        verbose=False
    )

    special_tokens = (
        tokenizer.num_special_tokens_to_add(
            pair=False
        )
    )

    chunk_size = max(
        1,
        model.max_seq_length
        - special_tokens
        - 8
    )

    overlap = min(
        CHUNK_OVERLAP,
        chunk_size - 1
    )

    step = chunk_size - overlap

    chunks = []

    truncated = False

    for start in range(
        0,
        len(token_ids),
        step
    ):

        if len(chunks) >= MAX_CHUNKS:

            truncated = True

            break

        end = min(
            start + chunk_size,
            len(token_ids)
        )

        chunk = tokenizer.decode(
            token_ids[start:end],
            skip_special_tokens=True
        ).strip()

        if chunk:

            chunks.append(chunk)

        if end >= len(token_ids):
            break

    return chunks, truncated


# Generate normalized document embedding
def create_document_embedding(
    chunks,
    model
):

    embeddings = model.encode(
        chunks,
        batch_size=16,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    document_embedding = np.mean(
        embeddings,
        axis=0
    )

    magnitude = np.linalg.norm(
        document_embedding
    )

    if magnitude == 0:

        raise ValueError(
            "Empty document embedding."
        )

    return (
        document_embedding / magnitude
    )


# Compare two embedding vectors
def compare_embeddings(
    resume_embedding,
    job_embedding
):

    resume_vector = np.asarray(
        resume_embedding,
        dtype=float
    ).reshape(1, -1)

    job_vector = np.asarray(
        job_embedding,
        dtype=float
    ).reshape(1, -1)

    if (
        np.linalg.norm(resume_vector) == 0
        or np.linalg.norm(job_vector) == 0
    ):

        raise ValueError(
            "Nonzero embeddings are required."
        )

    similarity = float(
        cosine_similarity(
            resume_vector,
            job_vector
        )[0][0]
    )

    similarity = max(
        -1.0,
        min(1.0, similarity)
    )

    score = round(
        max(0.0, similarity) * 100,
        2
    )

    return {
        "similarity": round(similarity, 6),
        "score": score
    }


# Generate semantic similarity
def calculate_semantic_similarity(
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

        with MODEL_LOCK:

            model = load_semantic_model()

            resume_chunks, resume_truncated = (
                create_text_chunks(
                    resume,
                    model
                )
            )

            job_chunks, job_truncated = (
                create_text_chunks(
                    job,
                    model
                )
            )

            if not resume_chunks or not job_chunks:

                return {
                    "success": False,
                    "score": None,
                    "message": (
                        "Insufficient text for "
                        "semantic comparison."
                    )
                }

            resume_embedding = (
                create_document_embedding(
                    resume_chunks,
                    model
                )
            )

            job_embedding = (
                create_document_embedding(
                    job_chunks,
                    model
                )
            )

        comparison = compare_embeddings(
            resume_embedding,
            job_embedding
        )

        return {
            "success": True,
            "version": SEMANTIC_VERSION,
            "model": MODEL_NAME,
            "method": (
                "Mean-pooled chunk embeddings "
                "and cosine similarity"
            ),
            "score": comparison["score"],
            "similarity": comparison["similarity"],
            "embedding_dimensions": int(
                resume_embedding.size
            ),
            "resume_chunks": len(resume_chunks),
            "job_chunks": len(job_chunks),
            "text_truncated": (
                resume_truncated
                or job_truncated
                or len(resume_text) > 100000
                or len(job_text) > 100000
            ),
            "message": (
                "Semantic similarity calculated."
            )
        }

    except Exception as error:

        LOGGER.warning(
            "Semantic comparison unavailable: %s",
            type(error).__name__
        )

        return {
            "success": False,
            "score": None,
            "message": (
                "Semantic matching is unavailable. "
                "Check the model installation and "
                "internet connection for initial download."
            )
        }
