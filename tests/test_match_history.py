
import pytest

from unittest.mock import patch

from services.match_history_service import (
    generate_job_hash,
    prepare_job_match_record,
    normalize_score,
    save_match,
    fetch_match,
    remove_match
)


# Create sample comparison
def create_sample_match():

    return {
        "success": True,
        "resume_analysis_id": 1,
        "resume_filename": "example.pdf",
        "job_title": "Python Developer",
        "company": "Example Company",
        "keyword_match": 80,
        "lexical_similarity": {
            "success": True,
            "score": 60
        },
        "semantic_similarity": {
            "success": True,
            "score": 85
        },
        "compatibility": {
            "success": True,
            "score": 77.5,
            "evaluation_type": "full"
        },
        "job_analysis": {
            "cleaned_text": (
                "Looking for a Python developer "
                "with React and MySQL experience."
            )
        }
    }


# Test stable hash
def test_stable_job_hash():

    first = generate_job_hash(
        "Developer",
        "Example",
        "Python and React"
    )

    second = generate_job_hash(
        "Developer",
        "Example",
        "Python and React"
    )

    assert first == second

    assert len(first) == 64


# Test normalized hash
def test_normalized_job_hash():

    first = generate_job_hash(
        "PYTHON DEVELOPER",
        "Example",
        "Python   and React"
    )

    second = generate_job_hash(
        "python developer",
        "example",
        "python and react"
    )

    assert first == second


# Test different job descriptions
def test_different_job_hash():

    first = generate_job_hash(
        "Developer",
        "Example",
        "Python"
    )

    second = generate_job_hash(
        "Developer",
        "Example",
        "Java"
    )

    assert first != second


# Test complete database record
def test_prepare_job_match():

    result = prepare_job_match_record(
        create_sample_match()
    )

    assert result["analysis_id"] == 1

    assert result[
        "compatibility_score"
    ] == 77.5

    assert result[
        "semantic_score"
    ] == 85


# Test nullable score
def test_nullable_score():

    assert normalize_score(None) is None


# Test invalid score
def test_invalid_score():

    with pytest.raises(ValueError):

        normalize_score(150)


# Test missing resume identifier
def test_missing_resume_id():

    result = create_sample_match()

    result.pop("resume_analysis_id")

    with pytest.raises(ValueError):

        prepare_job_match_record(result)


# Test missing compatibility analysis
def test_missing_compatibility():

    result = create_sample_match()

    result.pop("compatibility")

    with pytest.raises(ValueError):

        prepare_job_match_record(result)


# Test partial matching record
def test_partial_record():

    result = create_sample_match()

    result["semantic_similarity"] = {
        "success": False,
        "score": None
    }

    result["compatibility"] = {
        "score": 74.29,
        "evaluation_type": "partial"
    }

    record = prepare_job_match_record(
        result
    )

    assert record["semantic_score"] is None

    assert record["evaluation_type"] == "partial"


# Test successful save
def test_successful_save():

    with patch(
        "services.match_history_service.save_job_match",
        return_value=10
    ) as mock_save:

        response = save_match(
            1,
            create_sample_match()
        )

    assert response["success"]

    assert response["match_id"] == 10

    assert mock_save.call_args.args[0] == 1


# Test unavailable or unauthorized resume
def test_unauthorized_save():

    with patch(
        "services.match_history_service.save_job_match",
        return_value=None
    ):

        response = save_match(
            2,
            create_sample_match()
        )

    assert not response["success"]


# Test unavailable comparison
def test_unauthorized_fetch():

    with patch(
        "services.match_history_service.get_job_match",
        return_value=None
    ):

        response = fetch_match(2, 10)

    assert not response["success"]


# Test successful deletion
def test_successful_delete():

    with patch(
        "services.match_history_service.delete_job_match",
        return_value=True
    ):

        response = remove_match(1, 10)

    assert response["success"]


# Test unauthorized deletion
def test_unauthorized_delete():

    with patch(
        "services.match_history_service.delete_job_match",
        return_value=False
    ):

        response = remove_match(2, 10)

    assert not response["success"]


# Test database failure
def test_database_failure():

    with patch(
        "services.match_history_service.save_job_match",
        side_effect=RuntimeError(
            "Database unavailable"
        )
    ):

        response = save_match(
            1,
            create_sample_match()
        )

    assert not response["success"]
