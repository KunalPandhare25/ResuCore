
from services.similarity_service import (
    prepare_similarity_text,
    calculate_text_similarity
)


# Test lowercase conversion
def test_text_lowercase():

    result = prepare_similarity_text(
        "Python Developer"
    )

    assert result == "python developer"


# Test email removal
def test_email_removal():

    result = prepare_similarity_text(
        "Contact person@example.com for Python roles"
    )

    assert "person@example.com" not in result

    assert "python" in result


# Test URL removal
def test_url_removal():

    result = prepare_similarity_text(
        "Portfolio https://example.com Python"
    )

    assert "https://" not in result

    assert "python" in result


# Test whitespace normalization
def test_whitespace_normalization():

    result = prepare_similarity_text(
        "Python\n\n   Developer"
    )

    assert result == "python developer"


# Test identical documents
def test_identical_documents():

    result = calculate_text_similarity(
        "Python React MySQL",
        "Python React MySQL"
    )

    assert result["success"]

    assert result["score"] == 100


# Test unrelated documents
def test_unrelated_documents():

    result = calculate_text_similarity(
        "Python React MongoDB",
        "Accounting taxation auditing"
    )

    assert result["success"]

    assert result["score"] == 0


# Test partial similarity
def test_partial_similarity():

    result = calculate_text_similarity(
        "Python React MySQL",
        "Python Docker AWS"
    )

    assert result["success"]

    assert 0 < result["score"] < 100


# Test empty resume
def test_empty_resume():

    result = calculate_text_similarity(
        "",
        "Python Developer"
    )

    assert not result["success"]

    assert result["score"] is None


# Test empty job description
def test_empty_job():

    result = calculate_text_similarity(
        "Python Developer",
        ""
    )

    assert not result["success"]


# Test stop word documents
def test_stop_words():

    result = calculate_text_similarity(
        "the and is",
        "the and is"
    )

    assert not result["success"]


# Test shared terms
def test_shared_terms():

    result = calculate_text_similarity(
        "Python React",
        "Python Docker"
    )

    terms = [

        item["term"]

        for item in result["shared_terms"]
    ]

    assert "python" in terms


# Test job-specific terms
def test_job_specific_terms():

    result = calculate_text_similarity(
        "Python React",
        "Python Docker"
    )

    terms = [

        item["term"]

        for item in result["job_specific_terms"]
    ]

    assert "docker" in terms


# Test vocabulary generation
def test_vocabulary_size():

    result = calculate_text_similarity(
        "Python web development",
        "React web development"
    )

    assert result["vocabulary_size"] > 0


# Test similarity symmetry
def test_similarity_symmetry():

    first = calculate_text_similarity(
        "Python React MySQL",
        "Python Docker AWS"
    )

    second = calculate_text_similarity(
        "Python Docker AWS",
        "Python React MySQL"
    )

    assert first["score"] == second["score"]
