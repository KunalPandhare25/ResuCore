
import numpy as np

from unittest.mock import patch

from services.semantic_service import (
    compare_embeddings,
    calculate_semantic_similarity,
    create_text_chunks,
    create_document_embedding
)


# Test identical embeddings
def test_identical_embeddings():

    result = compare_embeddings(
        [1, 2, 3],
        [1, 2, 3]
    )

    assert result["score"] == 100


# Test orthogonal embeddings
def test_orthogonal_embeddings():

    result = compare_embeddings(
        [1, 0],
        [0, 1]
    )

    assert result["score"] == 0

    assert result["similarity"] == 0


# Test opposite embeddings
def test_opposite_embeddings():

    result = compare_embeddings(
        [1, 0],
        [-1, 0]
    )

    assert result["similarity"] == -1

    assert result["score"] == 0


# Test partial embedding similarity
def test_partial_embeddings():

    result = compare_embeddings(
        [1, 1],
        [1, 0]
    )

    assert result["score"] == 70.71


# Test score range
def test_semantic_score_range():

    result = compare_embeddings(
        [0.2, 0.5, 0.8],
        [0.6, 0.3, 0.7]
    )

    assert 0 <= result["score"] <= 100


# Test missing resume text
def test_empty_semantic_resume():

    result = calculate_semantic_similarity(
        "",
        "Software Developer"
    )

    assert not result["success"]

    assert result["score"] is None


# Test missing job description
def test_empty_semantic_job():

    result = calculate_semantic_similarity(
        "Software Developer",
        ""
    )

    assert not result["success"]


# Test model loading failure
def test_model_unavailable():

    with patch(
        "services.semantic_service.load_semantic_model",
        side_effect=RuntimeError("Model unavailable")
    ):

        result = calculate_semantic_similarity(
            "Python developer",
            "Software engineer"
        )

    assert not result["success"]

    assert result["score"] is None


# Mock tokenizer
class MockTokenizer:

    def encode(
        self,
        text,
        **kwargs
    ):

        return text.split()

    def decode(
        self,
        token_ids,
        **kwargs
    ):

        return " ".join(token_ids)

    def num_special_tokens_to_add(
        self,
        pair=False
    ):

        return 2


# Mock semantic model
class MockModel:

    tokenizer = MockTokenizer()

    max_seq_length = 64

    def encode(
        self,
        chunks,
        **kwargs
    ):

        return np.array([

            [0.6, 0.8, 0.0]

            for _ in chunks

        ])


# Test short text chunking
def test_short_text_chunks():

    chunks, truncated = create_text_chunks(
        "Python React MySQL",
        MockModel()
    )

    assert len(chunks) == 1

    assert not truncated


# Test long text chunking
def test_long_text_chunks():

    chunks, truncated = create_text_chunks(
        "Python developer " * 100,
        MockModel()
    )

    assert len(chunks) > 1

    assert not truncated


# Test normalized document embedding
def test_document_embedding():

    result = create_document_embedding(
        ["Python", "React"],
        MockModel()
    )

    assert len(result) == 3

    assert np.isclose(
        np.linalg.norm(result),
        1.0
    )


# Test complete semantic workflow
def test_complete_semantic_workflow():

    with patch(
        "services.semantic_service.load_semantic_model",
        return_value=MockModel()
    ):

        result = calculate_semantic_similarity(
            "Python developer",
            "Software engineer"
        )

    assert result["success"]

    assert result["score"] == 100

    assert result["embedding_dimensions"] == 3


# Test chunk processing limit
def test_chunk_limit():

    with patch(
        "services.semantic_service.MAX_CHUNKS",
        2
    ):

        chunks, truncated = create_text_chunks(
            "Python developer " * 1000,
            MockModel()
        )

    assert len(chunks) == 2

    assert truncated
