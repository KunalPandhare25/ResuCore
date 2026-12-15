import json
import pytest

from unittest.mock import patch

from services.ai_career_service import (
    prepare_career_payload,
    generate_career_recommendations
)

from services.career_path_service import (
    predict_career_paths
)

from utils.ai_schemas import get_ai_schema

from utils.ai_response_validator import (
    validate_career_recommendations_response
)


# Create sample career prediction
def create_prediction():

    return predict_career_paths({
        "technical_skills": [
            "Python",
            "SQL",
            "Machine Learning"
        ],
        "professional_skills": [
            "Communication",
            "Problem Solving"
        ],
        "interests": [
            "Artificial Intelligence",
            "Research and Discovery"
        ],
        "preferences": [
            "Researching Solutions",
            "Building Products"
        ]
    })


# Create sample AI payload
def create_payload():

    return prepare_career_payload(
        create_prediction()
    )


# Create sample structured response
def create_ai_data(payload):

    return {
        "career_overview": (
            "Explore careers aligned with "
            "your current professional profile."
        ),

        "career_recommendations": [
            {
                "role_id": role["role_id"],

                "why_it_fits": (
                    "Your interests align with "
                    "this career direction."
                ),

                "strengths_to_build_on": [
                    "Python fundamentals"
                ],

                "development_areas": [
                    "Practical technical projects"
                ],

                "first_steps": [
                    "Review introductory concepts"
                ],

                "tradeoffs": [
                    "Requires continuous learning"
                ]
            }
            for role in payload["ranked_career_roles"]
        ],

        "transition_strategy": [
            "Develop relevant practical skills"
        ],

        "next_30_days": [
            "Complete an introductory project"
        ],

        "decision_questions": [
            "Which responsibilities interest you most?"
        ],

        "review_notes": [
            "Review career requirements independently."
        ]
    }


def test_career_payload():

    payload = create_payload()

    assert len(
        payload["ranked_career_roles"]
    ) == 3


def test_invalid_career_prediction():

    with pytest.raises(ValueError):

        prepare_career_payload({
            "success": False
        })


def test_career_payload_privacy():

    result = create_prediction()

    result["profile"]["email"] = "private@example.com"

    payload = prepare_career_payload(result)

    assert "private@example.com" not in json.dumps(
        payload
    )


def test_career_schema():

    schema = get_ai_schema(
        "career_recommendations"
    )

    assert "career_recommendations" in schema["required"]


def test_valid_career_response():

    payload = create_payload()

    data = create_ai_data(payload)

    ids = [
        role["role_id"]
        for role in payload["ranked_career_roles"]
    ]

    result = validate_career_recommendations_response(
        json.dumps(data),
        ids
    )

    assert len(
        result["career_recommendations"]
    ) == 3


def test_invalid_career_role():

    payload = create_payload()

    data = create_ai_data(payload)

    data["career_recommendations"][0][
        "role_id"
    ] = "unknown_role"

    ids = [
        role["role_id"]
        for role in payload["ranked_career_roles"]
    ]

    with pytest.raises(ValueError):

        validate_career_recommendations_response(
            json.dumps(data),
            ids
        )


def test_invalid_career_count():

    payload = create_payload()

    data = create_ai_data(payload)

    data["career_recommendations"].pop()

    ids = [
        role["role_id"]
        for role in payload["ranked_career_roles"]
    ]

    with pytest.raises(ValueError):

        validate_career_recommendations_response(
            json.dumps(data),
            ids
        )


def test_career_consent_required():

    with patch(
        "services.ai_career_service.generate_ai_content"
    ) as mock_generate:

        result = generate_career_recommendations(
            create_payload(),
            consent=False
        )

    assert not result["success"]

    mock_generate.assert_not_called()


def test_successful_career_generation():

    payload = create_payload()

    with patch(
        "services.ai_career_service.generate_ai_content",
        return_value={
            "success": True,
            "provider": "Google Gemini",
            "model": "test-model",
            "content": json.dumps(
                create_ai_data(payload)
            ),
            "usage": {
                "total_tokens": 100
            }
        }
    ) as mock_generate:

        result = generate_career_recommendations(
            payload,
            consent=True
        )

    assert result["success"]

    assert result["task"] == "career_recommendations"

    assert mock_generate.call_args.kwargs[
        "task"
    ] == "career_recommendations"


def test_invalid_generated_career_response():

    with patch(
        "services.ai_career_service.generate_ai_content",
        return_value={
            "success": True,
            "content": "Invalid JSON"
        }
    ):

        result = generate_career_recommendations(
            create_payload(),
            consent=True
        )

    assert not result["success"]

    assert result["error_type"] == (
        "invalid_ai_response"
    )


def test_career_api_failure():

    with patch(
        "services.ai_career_service.generate_ai_content",
        return_value={
            "success": False,
            "error_type": "timeout",
            "message": "Request timed out."
        }
    ):

        result = generate_career_recommendations(
            create_payload(),
            consent=True
        )

    assert not result["success"]

    assert result["error_type"] == "timeout"


def test_career_ranking_preserved():

    payload = create_payload()

    data = create_ai_data(payload)

    data["career_recommendations"].reverse()

    ids = [
        role["role_id"]
        for role in payload["ranked_career_roles"]
    ]

    with pytest.raises(ValueError):

        validate_career_recommendations_response(
            json.dumps(data),
            ids
        )