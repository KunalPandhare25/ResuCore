from decimal import Decimal

from unittest.mock import patch

import pytest

from services.analytics_service import COUNT_FIELDS

from services.career_action_service import (
    build_career_milestones,
    generate_career_actions,
    prepare_career_context,
    build_action_center,
    fetch_action_center
)


@pytest.fixture
def analytics():

    return {

        "counts": {

            field: 0

            for field in COUNT_FIELDS
        },

        "latest_resume": None
    }


def test_empty_milestones(analytics):

    milestones = build_career_milestones(
        analytics["counts"]
    )

    assert len(milestones) == 4

    assert not any(

        item["recorded"]

        for item in milestones
    )


def test_resume_milestone(analytics):

    analytics["counts"]["resume_count"] = 1

    milestones = build_career_milestones(
        analytics["counts"]
    )

    assert milestones[0]["recorded"]


def test_empty_account_actions(analytics):

    actions = generate_career_actions(
        analytics["counts"]
    )

    assert len(actions) == 4

    assert actions[0]["action_id"] == "resume"


def test_resume_action_removed(analytics):

    analytics["counts"]["resume_count"] = 1

    actions = generate_career_actions(
        analytics["counts"]
    )

    assert all(

        item["action_id"] != "resume"

        for item in actions
    )


def test_partial_interview(analytics):

    analytics["counts"]["interview_count"] = 1

    milestones = build_career_milestones(
        analytics["counts"]
    )

    assert not milestones[-1]["recorded"]


def test_completed_milestones(analytics):

    counts = analytics["counts"]

    counts["resume_count"] = 1

    counts["job_match_count"] = 1

    counts["career_report_count"] = 1

    counts["fully_evaluated_interviews"] = 1

    result = build_action_center(
        analytics,
        {}
    )

    assert result["recorded_milestones"] == 4

    assert result["milestone_progress"] == 100

    assert result["actions"][0]["action_id"] == (
        "review_history"
    )


def test_private_filename_excluded(analytics):

    analytics["latest_resume"] = {

        "file_name": "private_resume.pdf",

        "total_skills": 10,

        "profile_coverage": 80
    }

    result = prepare_career_context(
        analytics,
        {}
    )

    assert "file_name" not in result[
        "latest_resume"
    ]


def test_database_score_conversion(analytics):

    details = {

        "latest_job_match": {

            "job_title": "Python Developer",

            "compatibility_score": Decimal("75.50"),

            "evaluation_type": "full"
        }
    }

    result = prepare_career_context(
        analytics,
        details
    )

    assert result["latest_job_match"][
        "compatibility_score"
    ] == 75.5


@patch(
    "services.career_action_service.fetch_analytics"
)
def test_invalid_user(mock_fetch):

    result = fetch_action_center(None)

    assert not result["success"]

    mock_fetch.assert_not_called()


@patch(
    "services.career_action_service.get_career_insight_data"
)
@patch(
    "services.career_action_service.fetch_analytics"
)
def test_fetch_action_center(
    mock_analytics,
    mock_details,
    analytics
):

    mock_analytics.return_value = {

        "success": True,

        "analytics": analytics
    }

    mock_details.return_value = {}

    result = fetch_action_center(1)

    assert result["success"]

    mock_analytics.assert_called_once_with(1)

    mock_details.assert_called_once_with(1)