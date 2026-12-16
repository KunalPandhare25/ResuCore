import pytest

from services.interview_performance_service import (
    calculate_average,
    calculate_percentage,
    build_interview_performance
)


@pytest.fixture
def completed_session():

    return {

        "session_id": "test-session",

        "status": "completed",

        "configuration": {

            "target_role": "Python Developer",

            "interview_type": "Mixed",

            "difficulty": "Beginner"
        },

        "questions": [

            {

                "question_number": 1,

                "category": "technical",

                "focus_area": "Python"
            },

            {

                "question_number": 2,

                "category": "technical",

                "focus_area": "REST APIs"
            },

            {

                "question_number": 3,

                "category": "hr",

                "focus_area": "Introduction"
            }
        ],

        "answers": [

            {

                "question_number": 1,

                "status": "answered",

                "evaluation": {

                    "overall_score": 80,

                    "scores": {

                        "relevance": 8,

                        "accuracy": 8,

                        "completeness": 8,

                        "clarity": 8
                    },

                    "missing_topics": [],

                    "improvements": []
                }
            },

            {

                "question_number": 2,

                "status": "answered",

                "evaluation": {

                    "overall_score": 60,

                    "scores": {

                        "relevance": 6,

                        "accuracy": 4,

                        "completeness": 8,

                        "clarity": 7
                    },

                    "missing_topics": [
                        "HTTP methods"
                    ],

                    "improvements": [
                        "Explain REST principles."
                    ]
                }
            },

            {

                "question_number": 3,

                "status": "skipped",

                "evaluation": None
            }
        ]
    }


def test_average():

    assert calculate_average([80, 60]) == 70


def test_empty_average():

    assert calculate_average([]) is None


def test_percentage():

    assert calculate_percentage(2, 4) == 50


def test_zero_total():

    assert calculate_percentage(0, 0) == 0


def test_performance_score(completed_session):

    result = build_interview_performance(
        completed_session
    )

    assert result["average_score"] == 70

    assert result["highest_score"] == 80

    assert result["lowest_score"] == 60


def test_evaluation_coverage(completed_session):

    result = build_interview_performance(
        completed_session
    )

    assert result["evaluation_coverage"] == 66.7


def test_answer_statistics(completed_session):

    result = build_interview_performance(
        completed_session
    )

    assert result["answered"] == 2

    assert result["skipped"] == 1

    assert result["evaluated"] == 2


def test_category_analysis(completed_session):

    result = build_interview_performance(
        completed_session
    )

    categories = {

        item["category"]: item

        for item in result["categories"]
    }

    assert categories["technical"]["average_score"] == 70

    assert categories["hr"]["average_score"] is None


def test_strength_detection(completed_session):

    result = build_interview_performance(
        completed_session
    )

    assert result["strengths"][0]["dimension"] == (
        "completeness"
    )


def test_development_areas(completed_session):

    result = build_interview_performance(
        completed_session
    )

    assert result["development_areas"][0]["dimension"] == (
        "accuracy"
    )


def test_learning_priorities(completed_session):

    result = build_interview_performance(
        completed_session
    )

    assert result["learning_priorities"][0]["focus_area"] == (
        "REST APIs"
    )


def test_no_evaluated_answers(completed_session):

    for answer in completed_session["answers"]:

        answer["evaluation"] = None

    result = build_interview_performance(
        completed_session
    )

    assert result["average_score"] is None

    assert result["evaluated"] == 0

    assert result["evaluation_coverage"] == 0


def test_active_interview_rejected(completed_session):

    completed_session["status"] = "active"

    with pytest.raises(ValueError):

        build_interview_performance(
            completed_session
        )