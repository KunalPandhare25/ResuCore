import pytest

from unittest.mock import patch

from services.interview_service import (
    validate_interview_configuration,
    prepare_manual_interview_context,
    prepare_resume_interview_context,
    prepare_job_interview_context,
    prepare_interview_payload
)


def test_valid_configuration():

    result = validate_interview_configuration(
        "Python Developer",
        "Technical",
        "Intermediate",
        5
    )

    assert result["target_role"] == (
        "Python Developer"
    )


def test_role_whitespace():

    result = validate_interview_configuration(
        "  Python Developer  ",
        "Technical",
        "Beginner",
        5
    )

    assert result["target_role"] == (
        "Python Developer"
    )


def test_empty_role():

    with pytest.raises(ValueError):

        validate_interview_configuration(
            "",
            "Technical",
            "Beginner",
            5
        )


def test_invalid_interview_type():

    with pytest.raises(ValueError):

        validate_interview_configuration(
            "Python Developer",
            "Unknown",
            "Beginner",
            5
        )


def test_invalid_difficulty():

    with pytest.raises(ValueError):

        validate_interview_configuration(
            "Python Developer",
            "Technical",
            "Unknown",
            5
        )


def test_invalid_question_count():

    with pytest.raises(ValueError):

        validate_interview_configuration(
            "Python Developer",
            "Technical",
            "Beginner",
            7
        )


def test_boolean_question_count():

    with pytest.raises(ValueError):

        validate_interview_configuration(
            "Python Developer",
            "Technical",
            "Beginner",
            True
        )


def test_manual_context():

    result = prepare_manual_interview_context(
        ["Python", "SQL"],
        "Personal project experience"
    )

    assert result["source"] == "manual"

    assert "Python" in result["recognized_skills"]


def test_empty_manual_context():

    result = prepare_manual_interview_context()

    assert result["recognized_skills"] == []


def test_invalid_manual_skills():

    with pytest.raises(ValueError):

        prepare_manual_interview_context(
            "Python"
        )


def test_invalid_skill_value():

    with pytest.raises(ValueError):

        prepare_manual_interview_context(
            ["Python", 100]
        )


def test_invalid_resume_context():

    with pytest.raises(ValueError):

        prepare_resume_interview_context(
            {"success": False}
        )


@patch(
    "services.interview_service.prepare_resume_context",
    return_value={
        "technical_skills": ["Python"]
    }
)
def test_resume_context(mock_prepare):

    result = prepare_resume_interview_context(
        {"success": True}
    )

    assert result["source"] == "resume"


def test_invalid_job_context():

    with pytest.raises(ValueError):

        prepare_job_interview_context(
            None
        )


def test_job_context():

    result = prepare_job_interview_context({

        "success": True,

        "job_title": "Python Developer",

        "overall": {

            "matched_skills": ["Python"],

            "missing_skills": ["Docker"]
        },

        "job_analysis": {

            "cleaned_text": (
                "Python and Docker required."
            )
        }
    })

    assert result["source"] == "job_match"

    assert "Docker" in result["potential_skill_gaps"]


def test_technical_payload():

    result = prepare_interview_payload(
        "Python Developer",
        "Technical",
        "Intermediate",
        5,
        {"source": "manual"}
    )

    assert result["allowed_question_categories"] == [
        "technical"
    ]


def test_hr_payload():

    result = prepare_interview_payload(
        "Software Developer",
        "HR",
        "Beginner",
        5,
        {"source": "manual"}
    )

    assert result["allowed_question_categories"] == [
        "hr"
    ]


def test_mixed_payload():

    result = prepare_interview_payload(
        "Software Developer",
        "Mixed",
        "Intermediate",
        10,
        {"source": "manual"}
    )

    assert len(
        result["allowed_question_categories"]
    ) == 4


def test_invalid_context_source():

    with pytest.raises(ValueError):

        prepare_interview_payload(
            "Python Developer",
            "Technical",
            "Beginner",
            5,
            {"source": "unknown"}
        )


def test_invalid_context():

    with pytest.raises(ValueError):

        prepare_interview_payload(
            "Python Developer",
            "Technical",
            "Beginner",
            5,
            None
        )