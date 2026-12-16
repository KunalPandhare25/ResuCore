import json
import pytest

from unittest.mock import patch

from services.interview_service import (
    prepare_interview_payload
)

from services.ai_interview_service import (
    generate_interview_questions
)

from utils.ai_response_validator import (
    validate_interview_questions_response
)

from utils.ai_schemas import (
    get_ai_schema
)

from utils.ai_prompts import (
    build_ai_prompt
)


def create_payload():

    return prepare_interview_payload(

        "Python Developer",

        "Technical",

        "Intermediate",

        5,

        {
            "source": "manual",
            "recognized_skills": ["Python"]
        }
    )


def create_question_data():

    return {

        "interview_overview": (
            "Technical Python practice interview."
        ),

        "questions": [

            {

                "question_number": index,

                "category": "technical",

                "difficulty": "Intermediate",

                "question": (
                    f"Explain Python concept {index}."
                ),

                "focus_area": "Python fundamentals",

                "expected_topics": [
                    "Technical understanding"
                ],

                "evaluation_guidance": (
                    "Evaluate conceptual accuracy."
                )
            }

            for index in range(1, 6)
        ],

        "preparation_notes": [
            "Explain your reasoning clearly."
        ]
    }


def validate_questions(data):

    return validate_interview_questions_response(

        json.dumps(data),

        expected_count=5,

        expected_difficulty="Intermediate",

        allowed_categories=["technical"]
    )


def test_interview_schema():

    schema = get_ai_schema(
        "interview_questions"
    )

    assert "questions" in schema["required"]


def test_interview_prompt():

    prompt = build_ai_prompt(
        "interview_questions",
        create_payload()
    )

    assert "Candidate data:" in prompt

    assert "Python Developer" in prompt


def test_valid_questions():

    result = validate_questions(
        create_question_data()
    )

    assert len(result["questions"]) == 5


def test_invalid_question_count():

    data = create_question_data()

    data["questions"].pop()

    with pytest.raises(ValueError):

        validate_questions(data)


def test_invalid_question_number():

    data = create_question_data()

    data["questions"][0]["question_number"] = 3

    with pytest.raises(ValueError):

        validate_questions(data)


def test_invalid_question_category():

    data = create_question_data()

    data["questions"][0]["category"] = "hr"

    with pytest.raises(ValueError):

        validate_questions(data)


def test_invalid_question_difficulty():

    data = create_question_data()

    data["questions"][0]["difficulty"] = (
        "Advanced"
    )

    with pytest.raises(ValueError):

        validate_questions(data)


def test_duplicate_questions():

    data = create_question_data()

    data["questions"][1]["question"] = (
        data["questions"][0]["question"]
    )

    with pytest.raises(ValueError):

        validate_questions(data)


def test_missing_expected_topics():

    data = create_question_data()

    data["questions"][0]["expected_topics"] = []

    with pytest.raises(ValueError):

        validate_questions(data)


def test_invalid_json():

    with pytest.raises(ValueError):

        validate_interview_questions_response(

            "Invalid JSON",

            5,

            "Intermediate",

            ["technical"]
        )


def test_consent_required():

    with patch(
        "services.ai_interview_service.generate_ai_content"
    ) as mock_generate:

        result = generate_interview_questions(
            create_payload(),
            consent=False
        )

    assert not result["success"]

    mock_generate.assert_not_called()


def test_successful_generation():

    with patch(

        "services.ai_interview_service.generate_ai_content",

        return_value={

            "success": True,

            "provider": "Google Gemini",

            "model": "test-model",

            "content": json.dumps(
                create_question_data()
            ),

            "usage": {
                "total_tokens": 150
            }
        }

    ) as mock_generate:

        result = generate_interview_questions(
            create_payload(),
            consent=True
        )

    assert result["success"]

    assert result["task"] == "interview_questions"

    assert len(
        result["data"]["questions"]
    ) == 5

    assert mock_generate.call_args.kwargs[
        "task"
    ] == "interview_questions"


def test_invalid_generated_response():

    with patch(

        "services.ai_interview_service.generate_ai_content",

        return_value={
            "success": True,
            "content": "Invalid response"
        }

    ):

        result = generate_interview_questions(
            create_payload(),
            consent=True
        )

    assert not result["success"]

    assert result["error_type"] == (
        "invalid_ai_response"
    )


def test_api_failure():

    with patch(

        "services.ai_interview_service.generate_ai_content",

        return_value={

            "success": False,

            "error_type": "timeout",

            "message": "Request timed out."
        }

    ):

        result = generate_interview_questions(
            create_payload(),
            consent=True
        )

    assert not result["success"]

    assert result["error_type"] == "timeout"


def test_invalid_payload():

    result = generate_interview_questions(
        {},
        consent=True
    )

    assert not result["success"]


def test_mixed_category_validation():

    data = create_question_data()

    with pytest.raises(ValueError):

        validate_interview_questions_response(

            json.dumps(data),

            5,

            "Intermediate",

            [
                "technical",
                "hr",
                "behavioral",
                "project"
            ]
        )