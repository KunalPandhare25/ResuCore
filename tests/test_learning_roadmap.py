
import json
import pytest

from unittest.mock import patch

from services.learning_roadmap_service import (
    validate_learning_preferences,
    prepare_roadmap_payload,
    generate_learning_roadmap
)

from utils.ai_response_validator import (
    validate_roadmap_response
)

from utils.ai_schemas import get_ai_schema


# Create sample career gap
def create_gap_result():

    return {
        "success": True,
        "job_title": "Python Developer",
        "matched_skills": [
            "Python",
            "MySQL"
        ],
        "missing_skills": [
            "Docker",
            "FastAPI"
        ]
    }


# Create learning preferences
def create_payload():

    return prepare_roadmap_payload(
        gap_result=create_gap_result(),
        selected_skills=["Docker"],
        weeks=4,
        weekly_hours=7,
        approach="Project-based"
    )


# Create sample AI response
def create_roadmap_data():

    return {
        "overview": (
            "Learn Docker fundamentals "
            "through practical activities."
        ),
        "learning_priorities": [
            "Container fundamentals"
        ],
        "weekly_plan": [
            {
                "week": week,
                "focus": f"Docker practice {week}",
                "topics": ["Docker"],
                "practical_task": (
                    "Complete a container exercise."
                ),
                "hours": 7,
                "checkpoint": (
                    "Explain the completed exercise."
                )
            }
            for week in range(1, 5)
        ],
        "portfolio_projects": [
            "Containerized web application"
        ],
        "success_indicators": [
            "Run an application in a container"
        ],
        "review_notes": [
            "Continue practicing."
        ]
    }


def test_valid_preferences():

    validate_learning_preferences(
        4,
        7,
        "Project-based"
    )


def test_invalid_duration():

    with pytest.raises(ValueError):

        validate_learning_preferences(
            5,
            7,
            "Project-based"
        )


def test_invalid_weekly_hours():

    with pytest.raises(ValueError):

        validate_learning_preferences(
            4,
            40,
            "Project-based"
        )


def test_invalid_approach():

    with pytest.raises(ValueError):

        validate_learning_preferences(
            4,
            7,
            "Invalid approach"
        )


def test_roadmap_payload():

    payload = create_payload()

    assert payload["duration_weeks"] == 4

    assert payload["total_available_hours"] == 28

    assert payload[
        "confirmed_learning_needs"
    ] == ["Docker"]


def test_empty_selected_skills():

    with pytest.raises(ValueError):

        prepare_roadmap_payload(
            create_gap_result(),
            [],
            4,
            7,
            "Project-based"
        )


def test_unrecognized_selected_skill():

    with pytest.raises(ValueError):

        prepare_roadmap_payload(
            create_gap_result(),
            ["Unrelated skill"],
            4,
            7,
            "Project-based"
        )


def test_roadmap_schema():

    schema = get_ai_schema(
        "learning_roadmap"
    )

    assert "weekly_plan" in schema["required"]


def test_valid_roadmap_response():

    result = validate_roadmap_response(
        json.dumps(create_roadmap_data()),
        expected_weeks=4,
        weekly_hours=7
    )

    assert len(result["weekly_plan"]) == 4


def test_invalid_roadmap_duration():

    data = create_roadmap_data()

    data["weekly_plan"].pop()

    with pytest.raises(ValueError):

        validate_roadmap_response(
            json.dumps(data),
            expected_weeks=4,
            weekly_hours=7
        )


def test_invalid_roadmap_hours():

    data = create_roadmap_data()

    data["weekly_plan"][0]["hours"] = 10

    with pytest.raises(ValueError):

        validate_roadmap_response(
            json.dumps(data),
            expected_weeks=4,
            weekly_hours=7
        )


def test_invalid_week_number():

    data = create_roadmap_data()

    data["weekly_plan"][0]["week"] = 5

    with pytest.raises(ValueError):

        validate_roadmap_response(
            json.dumps(data),
            expected_weeks=4,
            weekly_hours=7
        )


def test_roadmap_consent_required():

    with patch(
        "services.learning_roadmap_service.generate_ai_content"
    ) as mock_generate:

        result = generate_learning_roadmap(
            create_payload(),
            consent=False
        )

    assert not result["success"]

    mock_generate.assert_not_called()


def test_successful_roadmap_generation():

    with patch(
        "services.learning_roadmap_service.generate_ai_content",
        return_value={
            "success": True,
            "provider": "Google Gemini",
            "model": "test-model",
            "content": json.dumps(
                create_roadmap_data()
            ),
            "usage": {
                "total_tokens": 100
            }
        }
    ) as mock_generate:

        result = generate_learning_roadmap(
            create_payload(),
            consent=True
        )

    assert result["success"]

    assert result["task"] == "learning_roadmap"

    assert len(
        result["data"]["weekly_plan"]
    ) == 4

    assert mock_generate.call_args.kwargs[
        "task"
    ] == "learning_roadmap"


def test_invalid_generated_roadmap():

    with patch(
        "services.learning_roadmap_service.generate_ai_content",
        return_value={
            "success": True,
            "content": "Invalid response"
        }
    ):

        result = generate_learning_roadmap(
            create_payload(),
            consent=True
        )

    assert not result["success"]

    assert result["error_type"] == (
        "invalid_ai_response"
    )


def test_roadmap_api_failure():

    with patch(
        "services.learning_roadmap_service.generate_ai_content",
        return_value={
            "success": False,
            "error_type": "timeout",
            "message": "Request timed out."
        }
    ):

        result = generate_learning_roadmap(
            create_payload(),
            consent=True
        )

    assert not result["success"]

    assert result["error_type"] == "timeout"
