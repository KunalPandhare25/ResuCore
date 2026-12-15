import pytest

from unittest.mock import patch

from services.career_history_service import (
    valid_report_id,
    normalize_report_score,
    prepare_career_report,
    save_career_report,
    fetch_career_history,
    fetch_career_report,
    remove_career_report,
    validate_saved_roadmap
)


def create_gap_report():

    return {

        "success": True,

        "job_title": "Python Developer",

        "metrics": {
            "coverage": 75
        },

        "matched_skills": ["Python"],

        "missing_skills": ["Docker"]
    }


def create_roadmap():

    return {

        "success": True,

        "task": "learning_roadmap",

        "preferences": {
            "target_role": "Python Developer"
        },

        "data": {

            "weekly_plan": [

                {
                    "week": week,
                    "focus": f"Learning week {week}",
                    "hours": 7,
                    "topics": ["Python"],
                    "practical_task": "Build an application.",
                    "checkpoint": "Review the application."
                }

                for week in range(1, 5)
            ]
        }
    }


def test_valid_report_id():

    assert valid_report_id(1)


def test_invalid_report_id():

    assert not valid_report_id(True)

    assert not valid_report_id(-1)


def test_valid_score():

    assert normalize_report_score(75.123) == 75.12


def test_nullable_score():

    assert normalize_report_score(None) is None


def test_invalid_score():

    with pytest.raises(ValueError):

        normalize_report_score(120)


def test_invalid_boolean_score():

    with pytest.raises(ValueError):

        normalize_report_score(True)


def test_prepare_gap_report():

    prepared = prepare_career_report(
        "career_gap",
        create_gap_report(),
        "Gap analysis"
    )

    assert prepared["score"] == 75

    assert prepared["target_role"] == (
        "Python Developer"
    )


def test_invalid_report_type():

    with pytest.raises(ValueError):

        prepare_career_report(
            "unknown",
            create_gap_report(),
            "Report"
        )


def test_unsuccessful_report():

    with pytest.raises(ValueError):

        prepare_career_report(
            "career_gap",
            {"success": False},
            "Report"
        )


def test_empty_title():

    with pytest.raises(ValueError):

        prepare_career_report(
            "career_gap",
            create_gap_report(),
            ""
        )


def test_valid_roadmap():

    validate_saved_roadmap(
        create_roadmap()
    )


def test_invalid_roadmap_week():

    report = create_roadmap()

    report["data"]["weekly_plan"][0]["week"] = 3

    with pytest.raises(ValueError):

        validate_saved_roadmap(report)


def test_invalid_roadmap_hours():

    report = create_roadmap()

    report["data"]["weekly_plan"][0]["hours"] = 50

    with pytest.raises(ValueError):

        validate_saved_roadmap(report)


def test_report_privacy():

    report = create_gap_report()

    report["prompt"] = "Private prompt"

    report["raw_text"] = "Private resume content"

    prepared = prepare_career_report(
        "career_gap",
        report,
        "Gap analysis"
    )

    assert "prompt" not in prepared["report"]

    assert "raw_text" not in prepared["report"]


@patch(
    "services.career_history_service.insert_career_report",
    return_value=10
)
def test_successful_report_save(mock_insert):

    result = save_career_report(
        1,
        "career_gap",
        create_gap_report(),
        "Gap analysis"
    )

    assert result["success"]

    assert result["report_id"] == 10


def test_save_requires_user():

    result = save_career_report(
        None,
        "career_gap",
        create_gap_report(),
        "Gap analysis"
    )

    assert not result["success"]


@patch(
    "services.career_history_service.get_career_reports",
    return_value=[]
)
def test_empty_history(mock_history):

    result = fetch_career_history(1)

    assert result["success"]

    assert result["records"] == []


@patch(
    "services.career_history_service.get_career_report",
    return_value=None
)
def test_report_not_found(mock_fetch):

    result = fetch_career_report(
        1,
        10
    )

    assert not result["success"]


@patch(
    "services.career_history_service.delete_career_report",
    return_value=True
)
def test_report_deletion(mock_delete):

    result = remove_career_report(
        1,
        10
    )

    assert result["success"]


@patch(
    "services.career_history_service.insert_career_report",
    side_effect=RuntimeError("Database unavailable")
)
def test_save_database_failure(mock_insert):

    result = save_career_report(
        1,
        "career_gap",
        create_gap_report(),
        "Gap analysis"
    )

    assert not result["success"]