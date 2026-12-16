import pytest

from unittest.mock import patch

from services.interview_evaluation_service import (
    calculate_answer_score,
    classify_answer_score,
    validate_evaluation_response,
    prepare_evaluation_payload,
    evaluate_interview_answer
)


@pytest.fixture
def evaluation():

    return {

        "assessment": "The answer demonstrates basic knowledge.",

        "scores": {

            "relevance": 8,

            "accuracy": 7,

            "completeness": 6,

            "clarity": 9
        },

        "strengths": [
            "Relevant explanation"
        ],

        "improvements": [
            "Provide an example"
        ],

        "missing_topics": [],

        "improved_answer": (
            "Python is a high-level programming language."
        ),

        "learning_recommendations": [
            "Practice Python fundamentals"
        ]
    }


def test_weighted_score(evaluation):

    result = calculate_answer_score(
        evaluation["scores"]
    )

    assert result == 72.5


def test_perfect_score():

    scores = {

        "relevance": 10,

        "accuracy": 10,

        "completeness": 10,

        "clarity": 10
    }

    assert calculate_answer_score(scores) == 100


def test_zero_score():

    scores = {

        "relevance": 0,

        "accuracy": 0,

        "completeness": 0,

        "clarity": 0
    }

    assert calculate_answer_score(scores) == 0


@pytest.mark.parametrize(
    "invalid_score",
    [-1, 11, True, "8", 7.5, None]
)
def test_invalid_score(
    evaluation,
    invalid_score
):

    evaluation["scores"]["accuracy"] = invalid_score

    with pytest.raises(ValueError):

        calculate_answer_score(
            evaluation["scores"]
        )


def test_missing_score(evaluation):

    evaluation["scores"].pop("clarity")

    with pytest.raises(ValueError):

        calculate_answer_score(
            evaluation["scores"]
        )


def test_classification():

    assert classify_answer_score(90) == "Excellent answer"

    assert classify_answer_score(75) == "Good answer"

    assert classify_answer_score(55) == "Developing answer"

    assert classify_answer_score(30) == "Needs improvement"


def test_valid_evaluation(evaluation):

    result = validate_evaluation_response(
        evaluation
    )

    assert result["overall_score"] == 72.5

    assert result["rating"] == "Good answer"


def test_invalid_json():

    with pytest.raises(ValueError):

        validate_evaluation_response(
            "Invalid JSON"
        )


def test_missing_assessment(evaluation):

    evaluation.pop("assessment")

    with pytest.raises(ValueError):

        validate_evaluation_response(
            evaluation
        )


def test_invalid_strengths(evaluation):

    evaluation["strengths"] = "Invalid list"

    with pytest.raises(ValueError):

        validate_evaluation_response(
            evaluation
        )


def test_prepare_evaluation_payload():

    configuration = {

        "target_role": "Python Developer",

        "difficulty": "Beginner"
    }

    question = {

        "category": "technical",

        "question": "What is a Python list?",

        "expected_topics": [
            "Ordered collection"
        ],

        "evaluation_guidance": (
            "Evaluate understanding of lists."
        )
    }

    result = prepare_evaluation_payload(

        configuration,

        question,

        "A list stores multiple values."
    )

    assert result["target_role"] == "Python Developer"

    assert result["candidate_answer"] == (
        "A list stores multiple values."
    )


@patch(
    "services.interview_evaluation_service.generate_ai_content"
)
def test_consent_required(mock_generate):

    result = evaluate_interview_answer(

        {"candidate_answer": "Example answer"},

        consent=False
    )

    assert not result["success"]

    mock_generate.assert_not_called()


@patch(
    "services.interview_evaluation_service.generate_ai_content"
)
def test_successful_ai_evaluation(
    mock_generate,
    evaluation
):

    mock_generate.return_value = {

        "success": True,

        "content": evaluation,

        "provider": "Gemini"
    }

    result = evaluate_interview_answer(

        {"candidate_answer": "Example answer"},

        consent=True
    )

    assert result["success"]

    assert result["data"]["overall_score"] == 72.5

    assert (
        mock_generate.call_args.kwargs["task"]
        == "interview_evaluation"
    )