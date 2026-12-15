import pytest

from services.job_readiness_service import (
    READINESS_WEIGHTS,
    classify_job_readiness,
    build_readiness_priorities,
    analyze_job_readiness
)


def create_gap_result():

    return {
        "success": True,
        "job_title": "Full Stack Developer",
        "company": "Example Company",
        "metrics": {
            "coverage": 80
        },
        "matched_skills": [
            "Python",
            "React.js",
            "SQL"
        ],
        "missing_skills": [
            "Docker"
        ]
    }


def create_ratings():

    return {
        "technical_understanding": 3,
        "project_evidence": 4,
        "interview_preparation": 2,
        "application_preparation": 4
    }


def test_readiness_weights():

    assert sum(
        READINESS_WEIGHTS.values()
    ) == pytest.approx(1)


def test_complete_readiness():

    result = analyze_job_readiness(
        create_gap_result(),
        create_ratings()
    )

    assert result["success"]

    assert result["score"] == 70


def test_full_evaluation():

    result = analyze_job_readiness(
        create_gap_result(),
        create_ratings()
    )

    assert result["evaluation_type"] == "full"


def test_partial_evaluation():

    gap = create_gap_result()

    gap["metrics"]["coverage"] = None

    result = analyze_job_readiness(
        gap,
        create_ratings()
    )

    assert result["evaluation_type"] == "partial"


def test_invalid_gap():

    assert not analyze_job_readiness(
        None,
        create_ratings()
    )["success"]


def test_invalid_ratings():

    ratings = create_ratings()

    ratings["project_evidence"] = 8

    assert not analyze_job_readiness(
        create_gap_result(),
        ratings
    )["success"]


def test_missing_rating():

    ratings = create_ratings()

    ratings.pop("application_preparation")

    assert not analyze_job_readiness(
        create_gap_result(),
        ratings
    )["success"]


def test_high_priority():

    result = build_readiness_priorities({
        "interview_preparation": 20
    })

    assert result[0]["priority"] == "high"


def test_medium_priority():

    result = build_readiness_priorities({
        "technical_understanding": 60
    })

    assert result[0]["priority"] == "medium"


def test_maintain_priority():

    result = build_readiness_priorities({
        "project_evidence": 80
    })

    assert result[0]["priority"] == "maintain"


def test_unknown_priority():

    result = build_readiness_priorities({
        "skill_alignment": None
    })

    assert result[0]["priority"] == "review"


def test_priority_order():

    result = build_readiness_priorities({
        "technical_understanding": 60,
        "project_evidence": 80,
        "interview_preparation": 20
    })

    assert result[0]["dimension"] == (
        "interview_preparation"
    )


def test_readiness_classification():

    assert classify_job_readiness(90) == (
        "Strong preparation indicators"
    )


def test_insufficient_classification():

    assert classify_job_readiness(None) == (
        "Insufficient information"
    )


def test_recognized_skills_preserved():

    result = analyze_job_readiness(
        create_gap_result(),
        create_ratings()
    )

    assert "Python" in result["matched_skills"]

    assert "Docker" in result["missing_skills"]