from unittest.mock import patch

import pytest

from services.ai_career_insights_service import (
    prepare_insights_payload,
    validate_career_insights,
    generate_career_insights
)


@pytest.fixture
def insights():

    return {

        "overview": (
            "Establish a resume preparation baseline."
        ),

        "priorities": [

            {

                "action_id": "resume",

                "title": "Improve resume preparation",

                "rationale": (
                    "A saved analysis is not available."
                ),

                "steps": [

                    "Upload a resume.",

                    "Review the analysis."
                ],

                "checkpoint": (
                    "Complete and save one analysis."
                )
            }
        ],

        "review_notes": [

            "Based on available saved activity."
        ]
    }


def test_prepare_payload():

    center = {

        "context": {},

        "actions": [

            {"action_id": "resume"}
        ]
    }

    result = prepare_insights_payload(

        center,

        "Python Developer"
    )

    assert result["target_role"] == (
        "Python Developer"
    )

    assert result["allowed_action_ids"] == [
        "resume"
    ]


def test_valid_insights(insights):

    result = validate_career_insights(

        insights,

        ["resume"]
    )

    assert len(result["priorities"]) == 1


def test_invalid_action(insights):

    insights["priorities"][0]["action_id"] = (
        "unknown"
    )

    with pytest.raises(ValueError):

        validate_career_insights(

            insights,

            ["resume"]
        )


def test_duplicate_action(insights):

    insights["priorities"].append(

        insights["priorities"][0].copy()
    )

    with pytest.raises(ValueError):

        validate_career_insights(

            insights,

            ["resume"]
        )


def test_missing_steps(insights):

    insights["priorities"][0]["steps"] = []

    with pytest.raises(ValueError):

        validate_career_insights(

            insights,

            ["resume"]
        )


def test_invalid_json():

    with pytest.raises(ValueError):

        validate_career_insights(

            "Invalid JSON",

            ["resume"]
        )


@patch(
    "services.ai_career_insights_service.generate_ai_content"
)
def test_consent_required(mock_generate):

    result = generate_career_insights(

        {},

        consent=False
    )

    assert not result["success"]

    mock_generate.assert_not_called()


@patch(
    "services.ai_career_insights_service.generate_ai_content"
)
def test_successful_generation(
    mock_generate,
    insights
):

    mock_generate.return_value = {

        "success": True,

        "content": insights
    }

    payload = {

        "target_role": "Python Developer",

        "career_summary": {},

        "allowed_action_ids": ["resume"]
    }

    result = generate_career_insights(

        payload,

        consent=True
    )

    assert result["success"]

    assert result["data"]["priorities"][0][
        "action_id"
    ] == "resume"

    assert mock_generate.call_args.kwargs[
        "task"
    ] == "career_insights"