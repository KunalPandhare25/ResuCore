
import pytest

from services.compatibility_service import (
    ENGINE_WEIGHTS,
    calculate_compatibility,
    classify_compatibility,
    is_valid_score,
    build_skill_gap_intelligence,
    build_compatibility_intelligence
)


# Test total engine weights
def test_engine_weights():

    assert sum(
        ENGINE_WEIGHTS.values()
    ) == pytest.approx(1.0)


# Test complete weighted score
def test_full_compatibility():

    result = calculate_compatibility(
        80, 60, 85
    )

    assert result["success"]

    assert result["score"] == 77.5

    assert result["evaluation_type"] == "full"


# Test perfect compatibility
def test_perfect_compatibility():

    result = calculate_compatibility(
        100, 100, 100
    )

    assert result["score"] == 100


# Test genuine zero scores
def test_zero_compatibility():

    result = calculate_compatibility(
        0, 0, 0
    )

    assert result["success"]

    assert result["score"] == 0


# Test missing semantic engine
def test_partial_compatibility():

    result = calculate_compatibility(
        80, 60, None
    )

    assert result["score"] == 74.29

    assert result["evaluation_type"] == "partial"

    assert result["available_engines"] == 2


# Test missing keyword engine
def test_missing_keyword():

    result = calculate_compatibility(
        None, 60, 80
    )

    assert result["score"] == 72


# Test insufficient engines
def test_insufficient_engines():

    result = calculate_compatibility(
        80, None, None
    )

    assert not result["success"]

    assert result["score"] is None


# Test unavailable scores
def test_unavailable_scores():

    result = calculate_compatibility(
        None, None, None
    )

    assert result["evaluation_type"] == (
        "insufficient"
    )


# Test invalid scores
def test_invalid_scores():

    assert not is_valid_score(-1)

    assert not is_valid_score(101)

    assert not is_valid_score(float("nan"))

    assert not is_valid_score(float("inf"))

    assert not is_valid_score(True)

    assert not is_valid_score("80")


# Test contribution calculation
def test_contribution_consistency():

    result = calculate_compatibility(
        80, 60, 85
    )

    total = sum(

        item["contribution"]

        for item in result["breakdown"]
    )

    assert total == pytest.approx(
        result["score"]
    )


# Test score classification
def test_compatibility_classification():

    assert classify_compatibility(90) == (
        "Strong compatibility"
    )

    assert classify_compatibility(70) == (
        "Moderate compatibility"
    )

    assert classify_compatibility(50) == (
        "Developing compatibility"
    )

    assert classify_compatibility(20) == (
        "Limited compatibility"
    )


# Test skill gap intelligence
def test_skill_gap_intelligence():

    result = build_skill_gap_intelligence({
        "technical": {
            "missing_skills": [
                "Docker",
                "FastAPI"
            ],
            "job_skill_count": 5
        },
        "soft": {
            "missing_skills": [
                "Leadership"
            ],
            "job_skill_count": 2
        }
    })

    assert result["technical_gap_count"] == 2

    assert result["soft_gap_count"] == 1

    assert result["total_gaps"] == 3

    assert result[
        "technical_gap_percentage"
    ] == 40


# Test empty job skill categories
def test_empty_skill_categories():

    result = build_skill_gap_intelligence({})

    assert result["total_gaps"] == 0

    assert result[
        "technical_gap_percentage"
    ] is None


# Test complete intelligence
def test_complete_intelligence():

    result = build_compatibility_intelligence({
        "success": True,
        "keyword_match": 80,
        "lexical_similarity": {
            "success": True,
            "score": 60
        },
        "semantic_similarity": {
            "success": True,
            "score": 85
        },
        "technical": {
            "missing_skills": ["Docker"],
            "job_skill_count": 5
        },
        "soft": {
            "missing_skills": [],
            "job_skill_count": 0
        }
    })

    assert result["score"] == 77.5

    assert result["recommendations"]

    assert result["skill_gaps"][
        "total_gaps"
    ] == 1


# Test invalid matching result
def test_invalid_matching_result():

    result = build_compatibility_intelligence(
        None
    )

    assert not result["success"]
