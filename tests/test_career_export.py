import csv
import json
import hashlib

from io import StringIO

from unittest.mock import patch

import pytest

from services.career_export_service import (

    build_career_export,

    prepare_career_export,

    export_career_json,

    export_career_csv,

    safe_csv_value,

    get_current_ai_insights
)

from services.ai_career_insights_service import (
    prepare_insights_payload
)


@pytest.fixture
def center():

    return {

        "context": {

            "activity_counts": {

                "resume_count": 2,

                "job_match_count": 3,

                "ai_result_count": 1,

                "career_report_count": 2,

                "interview_count": 1
            },

            "latest_resume": {

                "skills_identified": 15,

                "profile_coverage": 80
            },

            "latest_job_match": None,

            "latest_career_report": None,

            "latest_interview": None
        },

        "milestones": [

            {

                "title": "Resume preparation",

                "recorded": True
            }
        ],

        "actions": [

            {

                "action_id": "resume",

                "title": "Review resume",

                "description": (
                    "Review professional information."
                )
            }
        ]
    }


@pytest.fixture
def trends():

    return {

        "start_date": "2026-12-01",

        "end_date": "2026-12-17",

        "total_activity": 3,

        "active_days": 1,

        "distribution": [

            {

                "activity_type": "Resume analyses",

                "total": 3,

                "percentage": 100
            }
        ],

        "activity_series": [

            {

                "date": "2026-12-01",

                "activity_type": "Resume analyses",

                "total": 3
            }
        ],

        "interview_groups": []
    }


def test_build_report(center, trends):

    report = build_career_export(
        center,
        trends
    )

    assert report["all_time_activity"][
        "Saved resume analyses"
    ] == 2

    assert report["period_activity"][
        "total_activity"
    ] == 3


def test_json_export(center, trends):

    report = build_career_export(
        center,
        trends
    )

    decoded = json.loads(
        export_career_json(report)
    )

    assert decoded["report_title"] == (
        "ResuCore Career Intelligence Report"
    )


def test_csv_export(center, trends):

    report = build_career_export(
        center,
        trends
    )

    result = export_career_csv(report)

    rows = list(

        csv.reader(

            StringIO(

                result.decode("utf-8-sig")
            )
        )
    )

    assert rows[0][0] == "section"

    assert any(

        row[2] == "Saved resume analyses"

        for row in rows[1:]
    )


@pytest.mark.parametrize(

    "value",

    [
        "=SUM(A1:A2)",
        "+123",
        "-123",
        "@example",
        "  =1+1"
    ]
)
def test_csv_formula_protection(value):

    assert safe_csv_value(value).startswith("'")


def test_safe_numeric_value():

    assert safe_csv_value(75) == 75


def test_no_ai_insights(center):

    assert get_current_ai_insights(

        center,

        None

    ) is None


def test_stale_ai_insights(center):

    stored = {

        "fingerprint": "outdated"
    }

    result = get_current_ai_insights(

        center,

        stored
    )

    assert result is None


def test_valid_cached_insights(center):

    target_role = "Python Developer"

    payload = prepare_insights_payload(

        center,

        target_role
    )

    fingerprint = hashlib.sha256(

        json.dumps(

            payload,

            sort_keys=True,

            ensure_ascii=False,

            allow_nan=False

        ).encode("utf-8")

    ).hexdigest()

    stored = {

        "fingerprint": fingerprint,

        "response": {

            "data": {

                "overview": "Review resume preparation.",

                "priorities": [

                    {

                        "action_id": "resume",

                        "title": "Review resume",

                        "rationale": "Establish a baseline.",

                        "steps": [

                            "Review recognized skills."
                        ],

                        "checkpoint": (

                            "Complete a resume analysis."
                        )
                    }
                ],

                "review_notes": []
            }
        }
    }

    result = get_current_ai_insights(

        center,

        stored,

        target_role
    )

    assert result is not None

    assert result["target_role"] == target_role


def test_private_report_data_excluded(center, trends):

    center["context"]["extracted_text"] = (
        "Private resume content"
    )

    center["context"]["email"] = (
        "private@example.com"
    )

    report = build_career_export(

        center,

        trends
    )

    serialized = export_career_json(
        report
    ).decode("utf-8")

    assert "Private resume content" not in serialized

    assert "private@example.com" not in serialized


def test_empty_interview_progress(center, trends):

    report = build_career_export(

        center,

        trends
    )

    assert report["interview_progress"] == []


@patch(
    "services.career_export_service.fetch_action_center"
)
def test_invalid_user(mock_fetch):

    result = prepare_career_export(None)

    assert not result["success"]

    mock_fetch.assert_not_called()


def test_invalid_period():

    result = prepare_career_export(

        1,

        days=15
    )

    assert not result["success"]


@patch(
    "services.career_export_service.fetch_career_trends"
)
@patch(
    "services.career_export_service.fetch_action_center"
)
def test_prepare_export(

    mock_center,

    mock_trends,

    center,

    trends
):

    mock_center.return_value = {

        "success": True,

        "data": center
    }

    mock_trends.return_value = {

        "success": True,

        "report": trends
    }

    result = prepare_career_export(

        1,

        30
    )

    assert result["success"]

    mock_center.assert_called_once_with(1)

    mock_trends.assert_called_once_with(1, 30)