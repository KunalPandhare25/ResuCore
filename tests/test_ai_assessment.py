import json
import pytest

from unittest.mock import patch

from services.ai_assessment_service import (
    prepare_assessment_payload,
    generate_assessment_guidance
)

from utils.ai_response_validator import (
    validate_assessment_response
)

from utils.ai_schemas import get_ai_schema


def create_result(task="job_readiness"):

    result = {
        "success": True,
        "assessment_type": task,
        "job_title": "Python Developer",
        "score": 70,
        "rating": "Promising preparation indicators",
        "evaluation_type": "full",
        "dimensions": {
            "skill_alignment": 80
        },
        "matched_skills": ["Python"],
        "missing_skills": ["Docker"],
        "priorities": [],
        "disclaimer": "Exploratory assessment."
    }

    if task == "reality_check":

        result.update({
            "goal": "Entry-level employment",
            "timeline": {
                "target_weeks": 12,
                "weekly_hours": 10,
                "total_learning_hours": 120
            },
            "observations": []
        })

    return result


def create_ai_data():

    return {
        "assessment_overview": (
            "Continue developing practical abilities."
        ),
        "strengths": ["Python fundamentals"],
        "development_priorities": [
            {
                "area": "Docker",
                "reason": "Potential skill gap.",
                "action": "Complete introductory exercises.",
                "priority": "high"
            }
        ],
        "next_steps": ["Review technical foundations"],
        "practical_tasks": ["Build a small application"],
        "progress_indicators": ["Complete practical exercises"],
        "review_notes": ["Review progress independently"]
    }


def test_readiness_payload():

    payload = prepare_assessment_payload(
        create_result()
    )

    assert payload["assessment_type"] == (
        "job_readiness"
    )


def test_reality_payload():

    payload = prepare_assessment_payload(
        create_result("reality_check")
    )

    assert payload["learning_budget"][
        "total_learning_hours"
    ] == 120


def test_invalid_assessment():

    with pytest.raises(ValueError):

        prepare_assessment_payload({
            "success": False
        })


def test_payload_privacy():

    result = create_result()

    result["email"] = "private@example.com"

    payload = prepare_assessment_payload(result)

    assert "private@example.com" not in json.dumps(
        payload
    )


def test_reality_schema():

    assert "assessment_overview" in get_ai_schema(
        "reality_check"
    )["required"]


def test_readiness_schema():

    assert "development_priorities" in get_ai_schema(
        "job_readiness"
    )["required"]


def test_valid_assessment_response():

    result = validate_assessment_response(
        json.dumps(create_ai_data())
    )

    assert result["assessment_overview"]


def test_invalid_priority():

    data = create_ai_data()

    data["development_priorities"][0][
        "priority"
    ] = "unknown"

    with pytest.raises(ValueError):

        validate_assessment_response(
            json.dumps(data)
        )


def test_consent_required():

    with patch(
        "services.ai_assessment_service.generate_ai_content"
    ) as mock_generate:

        result = generate_assessment_guidance(
            prepare_assessment_payload(create_result()),
            consent=False
        )

    assert not result["success"]

    mock_generate.assert_not_called()


def test_successful_generation():

    payload = prepare_assessment_payload(
        create_result()
    )

    with patch(
        "services.ai_assessment_service.generate_ai_content",
        return_value={
            "success": True,
            "provider": "Google Gemini",
            "model": "test-model",
            "content": json.dumps(
                create_ai_data()
            ),
            "usage": {
                "total_tokens": 100
            }
        }
    ) as mock_generate:

        result = generate_assessment_guidance(
            payload,
            consent=True
        )

    assert result["success"]

    assert result["task"] == "job_readiness"

    assert mock_generate.call_args.kwargs[
        "task"
    ] == "job_readiness"


def test_invalid_ai_response():

    with patch(
        "services.ai_assessment_service.generate_ai_content",
        return_value={
            "success": True,
            "content": "Invalid JSON"
        }
    ):

        result = generate_assessment_guidance(
            prepare_assessment_payload(create_result()),
            consent=True
        )

    assert not result["success"]

    assert result["error_type"] == (
        "invalid_ai_response"
    )


def test_api_failure():

    with patch(
        "services.ai_assessment_service.generate_ai_content",
        return_value={
            "success": False,
            "error_type": "timeout",
            "message": "Request timed out."
        }
    ):

        result = generate_assessment_guidance(
            prepare_assessment_payload(create_result()),
            consent=True
        )

    assert not result["success"]

    assert result["error_type"] == "timeout"