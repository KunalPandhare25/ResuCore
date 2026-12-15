import pytest

from services.reality_check_service import (
    REALITY_WEIGHTS,
    validate_rating,
    rating_to_percentage,
    calculate_weighted_score,
    validate_career_expectations,
    classify_reality_score,
    analyze_reality_check
)


def create_gap_result():

    return {
        "success": True,
        "job_title": "Python Developer",
        "company": "Example Company",
        "metrics": {
            "coverage": 75
        },
        "matched_skills": ["Python", "SQL"],
        "missing_skills": ["Docker"]
    }


def create_ratings():

    return {
        "technical_understanding": 3,
        "project_preparation": 4,
        "interview_preparation": 2,
        "learning_consistency": 3
    }


def test_reality_weights():

    assert sum(
        REALITY_WEIGHTS.values()
    ) == pytest.approx(1)


def test_valid_rating():

    assert validate_rating(3) == 3


def test_invalid_rating():

    with pytest.raises(ValueError):

        validate_rating(6)


def test_boolean_rating():

    with pytest.raises(ValueError):

        validate_rating(True)


def test_rating_percentage():

    assert rating_to_percentage(4) == 80


def test_weighted_score():

    dimensions = {
        "skill_alignment": 75,
        "technical_understanding": 60,
        "project_preparation": 80,
        "interview_preparation": 40,
        "learning_consistency": 60
    }

    assert calculate_weighted_score(
        dimensions,
        REALITY_WEIGHTS
    ) == 68


def test_partial_score():

    result = calculate_weighted_score(
        {
            "skill_alignment": None,
            "technical_understanding": 80,
            "project_preparation": 80
        },
        REALITY_WEIGHTS
    )

    assert result == 80


def test_insufficient_dimensions():

    assert calculate_weighted_score(
        {"skill_alignment": 80},
        REALITY_WEIGHTS
    ) is None


def test_invalid_dimension():

    with pytest.raises(ValueError):

        calculate_weighted_score(
            {"skill_alignment": 120},
            REALITY_WEIGHTS
        )


def test_invalid_timeline():

    with pytest.raises(ValueError):

        validate_career_expectations(
            "Entry-level employment",
            5,
            10
        )


def test_invalid_learning_hours():

    with pytest.raises(ValueError):

        validate_career_expectations(
            "Entry-level employment",
            12,
            50
        )


def test_reality_classification():

    assert classify_reality_score(85) == (
        "Strong preparation foundation"
    )


def test_complete_reality_analysis():

    result = analyze_reality_check(
        create_gap_result(),
        "Entry-level employment",
        12,
        10,
        create_ratings()
    )

    assert result["success"]

    assert result["score"] == 68


def test_learning_budget():

    result = analyze_reality_check(
        create_gap_result(),
        "Entry-level employment",
        12,
        10,
        create_ratings()
    )

    assert result["timeline"][
        "total_learning_hours"
    ] == 120


def test_invalid_gap_analysis():

    result = analyze_reality_check(
        None,
        "Entry-level employment",
        12,
        10,
        create_ratings()
    )

    assert not result["success"]


def test_missing_rating():

    ratings = create_ratings()

    ratings.pop("learning_consistency")

    result = analyze_reality_check(
        create_gap_result(),
        "Entry-level employment",
        12,
        10,
        ratings
    )

    assert not result["success"]


def test_reality_observations():

    result = analyze_reality_check(
        create_gap_result(),
        "Entry-level employment",
        4,
        2,
        create_ratings()
    )

    titles = [
        item["title"]
        for item in result["observations"]
    ]

    assert "Review the target timeline" in titles

    assert "Limited weekly learning budget" in titles


def test_partial_reality_evaluation():

    gap = create_gap_result()

    gap["metrics"]["coverage"] = None

    result = analyze_reality_check(
        gap,
        "Entry-level employment",
        12,
        10,
        create_ratings()
    )

    assert result["evaluation_type"] == "partial"