from unittest.mock import patch

from services.career_progress_service import (
    calculate_roadmap_progress,
    fetch_roadmap_progress,
    set_week_completion
)


def create_weekly_plan():

    return [

        {
            "week": week,

            "focus": f"Learning week {week}",

            "hours": 7,

            "topics": ["Python"],

            "practical_task": "Build an application.",

            "checkpoint": "Review implementation."
        }

        for week in range(1, 9)
    ]


def test_initial_progress():

    result = calculate_roadmap_progress(
        create_weekly_plan(),
        []
    )

    assert result["percentage"] == 0

    assert result["total_weeks"] == 8


def test_single_completed_week():

    result = calculate_roadmap_progress(
        create_weekly_plan(),
        [
            {
                "week_number": 1,
                "completed": True
            }
        ]
    )

    assert result["percentage"] == 12.5


def test_multiple_completed_weeks():

    result = calculate_roadmap_progress(
        create_weekly_plan(),
        [
            {
                "week_number": week,
                "completed": True
            }
            for week in range(1, 4)
        ]
    )

    assert result["percentage"] == 37.5

    assert result["completed_weeks"] == 3


def test_total_planned_hours():

    result = calculate_roadmap_progress(
        create_weekly_plan(),
        []
    )

    assert result["total_planned_hours"] == 56


def test_completed_planned_hours():

    result = calculate_roadmap_progress(
        create_weekly_plan(),
        [
            {
                "week_number": 1,
                "completed": True
            }
        ]
    )

    assert result["completed_planned_hours"] == 7

    assert result["remaining_planned_hours"] == 49


def test_next_milestone():

    result = calculate_roadmap_progress(
        create_weekly_plan(),
        [
            {
                "week_number": 1,
                "completed": True
            }
        ]
    )

    assert result["next_milestone"]["week"] == 2


def test_completed_roadmap():

    result = calculate_roadmap_progress(
        create_weekly_plan(),
        [
            {
                "week_number": week,
                "completed": True
            }
            for week in range(1, 9)
        ]
    )

    assert result["fully_completed"]

    assert result["percentage"] == 100

    assert result["next_milestone"] is None


def test_duplicate_progress_records():

    result = calculate_roadmap_progress(
        create_weekly_plan(),
        [
            {
                "week_number": 1,
                "completed": True
            },
            {
                "week_number": 1,
                "completed": True
            }
        ]
    )

    assert result["completed_weeks"] == 1


def test_invalid_week_ignored():

    result = calculate_roadmap_progress(
        create_weekly_plan(),
        [
            {
                "week_number": 20,
                "completed": True
            }
        ]
    )

    assert result["completed_weeks"] == 0


def test_pending_week():

    result = calculate_roadmap_progress(
        create_weekly_plan(),
        [
            {
                "week_number": 1,
                "completed": False
            }
        ]
    )

    assert result["percentage"] == 0


def test_empty_roadmap():

    result = calculate_roadmap_progress(
        [],
        []
    )

    assert result["percentage"] == 0

    assert not result["fully_completed"]


def test_invalid_progress_user():

    result = set_week_completion(
        None,
        1,
        1,
        True
    )

    assert not result["success"]


def test_invalid_week_number():

    result = set_week_completion(
        1,
        1,
        20,
        True
    )

    assert not result["success"]


def test_invalid_completion_value():

    result = set_week_completion(
        1,
        1,
        1,
        "True"
    )

    assert not result["success"]


@patch(
    "services.career_progress_service.update_roadmap_week",
    return_value=True
)
def test_successful_week_update(mock_update):

    result = set_week_completion(
        1,
        10,
        1,
        True
    )

    assert result["success"]

    mock_update.assert_called_once_with(
        1,
        10,
        1,
        True
    )


@patch(
    "services.career_progress_service.update_roadmap_week",
    return_value=False
)
def test_unauthorized_week_update(mock_update):

    result = set_week_completion(
        2,
        10,
        1,
        True
    )

    assert not result["success"]


@patch(
    "services.career_progress_service.fetch_career_report",
    return_value={
        "success": False,
        "message": "Career report not found."
    }
)
def test_unauthorized_progress_fetch(mock_fetch):

    result = fetch_roadmap_progress(
        2,
        10
    )

    assert not result["success"]


@patch(
    "services.career_progress_service.update_roadmap_week",
    side_effect=RuntimeError("Database unavailable")
)
def test_progress_database_failure(mock_update):

    result = set_week_completion(
        1,
        10,
        1,
        True
    )

    assert not result["success"]