import pytest

from unittest.mock import patch

from services.ai_interview_improvement_service import (
    prepare_improvement_payload,
    validate_improvement_response,
    generate_interview_improvement
)


@pytest.fixture
def improvement_plan():

    return {

        "overview": "Improve technical fundamentals.",

        "learning_priorities": [
            "Python",
            "REST APIs"
        ],

        "daily_plan": [

            {

                "day": day,

                "focus": "Python concepts",

                "study_task": "Review Python fundamentals.",

                "practice_question": "Explain Python lists.",

                "checkpoint": "Explain with an example."
            }

            for day in range(1, 8)
        ],

        "answering_strategies": [
            "Use practical examples."
        ],

        "success_indicators": [
            "Explain concepts independently."
        ],

        "review_notes": [
            "Based on evaluated written answers."
        ]
    }


@pytest.fixture
def performance_report():

    return {

        "target_role": "Python Developer",

        "interview_type": "Technical",

        "difficulty": "Beginner",

        "average_score": 70,

        "total_questions": 5,

        "evaluated": 3,

        "evaluation_coverage": 60,

        "dimensions": [],

        "categories": [],

        "learning_priorities": [],

        "recommendations": []
    }


def test_prepare_payload(performance_report):

    result = prepare_improvement_payload(

        performance_report,

        30
    )

    assert result["plan_days"] == 7

    assert result["study_minutes_per_day"] == 30

    assert result["average_score"] == 70


def test_invalid_study_time(performance_report):

    with pytest.raises(ValueError):

        prepare_improvement_payload(

            performance_report,

            0
        )


def test_no_evaluated_answers(performance_report):

    performance_report["evaluated"] = 0

    with pytest.raises(ValueError):

        prepare_improvement_payload(
            performance_report
        )


def test_valid_improvement_plan(improvement_plan):

    result = validate_improvement_response(
        improvement_plan
    )

    assert len(result["daily_plan"]) == 7


def test_invalid_day_count(improvement_plan):

    improvement_plan["daily_plan"].pop()

    with pytest.raises(ValueError):

        validate_improvement_response(
            improvement_plan
        )


def test_invalid_day_sequence(improvement_plan):

    improvement_plan["daily_plan"][0]["day"] = 3

    with pytest.raises(ValueError):

        validate_improvement_response(
            improvement_plan
        )


def test_missing_overview(improvement_plan):

    improvement_plan.pop("overview")

    with pytest.raises(ValueError):

        validate_improvement_response(
            improvement_plan
        )


def test_invalid_json():

    with pytest.raises(ValueError):

        validate_improvement_response(
            "Invalid JSON"
        )


@patch(
    "services.ai_interview_improvement_service.generate_ai_content"
)
def test_consent_required(mock_generate):

    result = generate_interview_improvement(

        {},

        consent=False
    )

    assert not result["success"]

    mock_generate.assert_not_called()


@patch(
    "services.ai_interview_improvement_service.generate_ai_content"
)
def test_successful_generation(
    mock_generate,
    improvement_plan,
    performance_report
):

    mock_generate.return_value = {

        "success": True,

        "content": improvement_plan
    }

    payload = prepare_improvement_payload(
        performance_report
    )

    result = generate_interview_improvement(

        payload,

        consent=True
    )

    assert result["success"]

    assert len(result["data"]["daily_plan"]) == 7

    assert (

        mock_generate.call_args.kwargs["task"]

        == "interview_improvement"
    )