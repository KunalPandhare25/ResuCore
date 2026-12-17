from datetime import date, datetime

from unittest.mock import patch

import pytest

from services.trends_service import (
    calculate_date_range,
    build_activity_series,
    build_activity_distribution,
    group_interview_trends,
    build_trend_report,
    fetch_career_trends
)


def test_date_range():

    start, end = calculate_date_range(

        7,

        today=date(2026, 12, 17)
    )

    assert start == date(2026, 12, 11)

    assert end == date(2026, 12, 18)


@pytest.mark.parametrize(

    "days",

    [0, -1, 15, True, "30"]
)
def test_invalid_period(days):

    with pytest.raises(ValueError):

        calculate_date_range(days)


def test_empty_activity_series():

    result = build_activity_series(

        [],

        date(2026, 12, 1),

        date(2026, 12, 3)
    )

    assert len(result) == 10

    assert all(

        item["total"] == 0

        for item in result
    )


def test_missing_date_population():

    activity = [

        {

            "activity_date": date(
                2026, 12, 1
            ),

            "activity_type": "Resume analyses",

            "total": 3
        }
    ]

    series = build_activity_series(

        activity,

        date(2026, 12, 1),

        date(2026, 12, 3)
    )

    second_day = [

        item

        for item in series

        if item["date"] == "2026-12-02"
    ]

    assert all(

        item["total"] == 0

        for item in second_day
    )


def test_activity_distribution():

    series = [

        {

            "date": "2026-12-01",

            "activity_type": "Resume analyses",

            "total": 3
        },

        {

            "date": "2026-12-01",

            "activity_type": "Job matches",

            "total": 1
        }
    ]

    result = build_activity_distribution(
        series
    )

    assert result["total_activity"] == 4

    assert result["active_days"] == 1

    assert result["distribution"][0][
        "percentage"
    ] == 75


def test_empty_distribution():

    result = build_activity_distribution([])

    assert result["total_activity"] == 0

    assert result["active_days"] == 0


def test_interview_grouping():

    records = [

        {

            "target_role": "Python Developer",

            "interview_type": "Technical",

            "difficulty": "Beginner",

            "question_count": 5
        },

        {

            "target_role": "Python Developer",

            "interview_type": "Technical",

            "difficulty": "Advanced",

            "question_count": 5
        }
    ]

    groups = group_interview_trends(records)

    assert len(groups) == 2


def test_complete_trend_report():

    data = {

        "activity": [],

        "interviews": []
    }

    result = build_trend_report(

        data,

        date(2026, 12, 1),

        date(2026, 12, 8)
    )

    assert result["total_activity"] == 0

    assert len(result["activity_series"]) == 35

    assert result["end_date"] == "2026-12-07"


@patch(
    "services.trends_service.get_trend_data"
)
def test_fetch_trends(mock_fetch):

    mock_fetch.return_value = {

        "activity": [],

        "interviews": []
    }

    result = fetch_career_trends(1, 30)

    assert result["success"]

    mock_fetch.assert_called_once()


@patch(
    "services.trends_service.get_trend_data"
)
def test_invalid_user(mock_fetch):

    result = fetch_career_trends(None)

    assert not result["success"]

    mock_fetch.assert_not_called()


@patch(
    "services.trends_service.get_trend_data"
)
def test_database_failure(mock_fetch):

    mock_fetch.side_effect = Exception(
        "Database unavailable"
    )

    result = fetch_career_trends(1)

    assert not result["success"]