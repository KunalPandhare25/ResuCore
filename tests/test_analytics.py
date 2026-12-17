import pytest

from unittest.mock import patch

from services.analytics_service import (
    COUNT_FIELDS,
    valid_user_id,
    build_analytics_summary,
    generate_next_action,
    fetch_analytics
)

from database.analytics_repository import (
    get_analytics_data
)


@pytest.fixture
def analytics_data():

    return {

        "counts": {

            field: 0

            for field in COUNT_FIELDS
        },

        "latest_resume": None
    }


@pytest.mark.parametrize(

    "value",

    [None, True, 0, -1, "1"]
)
def test_invalid_user(value):

    assert not valid_user_id(value)


def test_empty_analytics(analytics_data):

    result = build_analytics_summary(
        analytics_data
    )

    assert result["total_saved_activity"] == 0

    assert result["latest_resume"] is None

    assert result["fully_evaluated_percentage"] == 0

    assert result["next_action"]["page"] == (
        "resume_analyzer"
    )


def test_recommend_job_matcher(analytics_data):

    counts = analytics_data["counts"]

    counts["resume_count"] = 1

    result = generate_next_action(counts)

    assert result["page"] == "job_matcher"


def test_recommend_career_gap(analytics_data):

    counts = analytics_data["counts"]

    counts["resume_count"] = 1

    counts["job_match_count"] = 1

    result = generate_next_action(counts)

    assert result["page"] == "career_gap"


def test_recommend_interview(analytics_data):

    counts = analytics_data["counts"]

    counts["resume_count"] = 1

    counts["job_match_count"] = 1

    counts["career_report_count"] = 1

    result = generate_next_action(counts)

    assert result["page"] == "mock_interview"


def test_interview_evaluation_coverage(
    analytics_data
):

    counts = analytics_data["counts"]

    counts["interview_count"] = 4

    counts["fully_evaluated_interviews"] = 3

    result = build_analytics_summary(
        analytics_data
    )

    assert result["fully_evaluated_percentage"] == 75


def test_recommend_history(analytics_data):

    counts = analytics_data["counts"]

    counts["resume_count"] = 1

    counts["job_match_count"] = 1

    counts["career_report_count"] = 1

    counts["interview_count"] = 1

    counts["fully_evaluated_interviews"] = 1

    result = generate_next_action(counts)

    assert result["page"] == "profile"


def test_latest_resume(analytics_data):

    analytics_data["latest_resume"] = {

        "analysis_id": 1,

        "file_name": "resume.pdf",

        "total_skills": 15,

        "profile_coverage": 85.5
    }

    result = build_analytics_summary(
        analytics_data
    )

    assert result["latest_resume"]["total_skills"] == 15

    assert result["latest_resume"][
        "profile_coverage"
    ] == 85.5


@patch(
    "services.analytics_service.get_analytics_data"
)
def test_fetch_analytics(
    mock_fetch,
    analytics_data
):

    mock_fetch.return_value = analytics_data

    result = fetch_analytics(1)

    assert result["success"]

    mock_fetch.assert_called_once_with(1)


@patch(
    "services.analytics_service.get_analytics_data"
)
def test_database_failure(mock_fetch):

    mock_fetch.side_effect = Exception(
        "Database unavailable"
    )

    result = fetch_analytics(1)

    assert not result["success"]


@patch(
    "database.analytics_repository.get_connection"
)
def test_repository_user_isolation(
    mock_connection,
    analytics_data
):

    connection = mock_connection.return_value

    cursor = connection.cursor.return_value

    cursor.fetchone.side_effect = [

        analytics_data["counts"],

        None
    ]

    get_analytics_data(5)

    calls = cursor.execute.call_args_list

    first_parameters = calls[0].args[1]

    second_parameters = calls[1].args[1]

    assert first_parameters == (5,) * 8

    assert second_parameters == (5,)

    cursor.close.assert_called_once()

    connection.close.assert_called_once()