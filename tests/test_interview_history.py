import pytest

from unittest.mock import patch

from services.interview_session_service import (
    create_interview_session,
    submit_interview_answer,
    skip_interview_question
)

from services.interview_history_service import (
    valid_identifier,
    prepare_interview_record,
    save_interview,
    fetch_interview_history,
    fetch_saved_interview,
    remove_interview
)


@pytest.fixture
def completed_session():

    response = {

        "success": True,

        "configuration": {

            "target_role": "Python Developer",

            "interview_type": "Technical",

            "difficulty": "Beginner",

            "question_count": 2
        },

        "data": {

            "questions": [

                {

                    "question_number": 1,

                    "category": "technical",

                    "focus_area": "Python",

                    "question": "What is Python?"
                },

                {

                    "question_number": 2,

                    "category": "technical",

                    "focus_area": "Data structures",

                    "question": "What is a tuple?"
                }
            ]
        }
    }

    session = create_interview_session(
        response
    )

    submit_interview_answer(

        session,

        "Python is a programming language."
    )

    skip_interview_question(
        session
    )

    return session


def test_valid_identifier():

    assert valid_identifier(1)


@pytest.mark.parametrize(
    "value",
    [None, True, -1, 0, "1"]
)
def test_invalid_identifier(value):

    assert not valid_identifier(value)


def test_prepare_record(completed_session):

    result = prepare_interview_record(
        completed_session
    )

    assert result["question_count"] == 2

    assert result["answered_count"] == 1

    assert result["skipped_count"] == 1

    assert result["status"] == "completed"


def test_active_interview_rejected(
    completed_session
):

    completed_session["status"] = "active"

    with pytest.raises(ValueError):

        prepare_interview_record(
            completed_session
        )


@patch(
    "services.interview_history_service.save_interview_session"
)
def test_save_without_consent(
    mock_save,
    completed_session
):

    result = save_interview(

        1,

        completed_session,

        consent=False
    )

    assert not result["success"]

    mock_save.assert_not_called()


@patch(
    "services.interview_history_service.save_interview_session"
)
def test_save_interview(
    mock_save,
    completed_session
):

    mock_save.return_value = 5

    result = save_interview(

        1,

        completed_session,

        consent=True
    )

    assert result["success"]

    assert result["history_id"] == 5

    mock_save.assert_called_once()


@patch(
    "services.interview_history_service.get_interview_history"
)
def test_fetch_history(mock_history):

    mock_history.return_value = []

    result = fetch_interview_history(1)

    assert result["success"]

    assert result["records"] == []

    mock_history.assert_called_once_with(1)


@patch(
    "services.interview_history_service.get_saved_interview"
)
def test_fetch_saved_interview(mock_fetch):

    mock_fetch.return_value = {
        "history_id": 5
    }

    result = fetch_saved_interview(1, 5)

    assert result["success"]

    mock_fetch.assert_called_once_with(1, 5)


@patch(
    "services.interview_history_service.get_saved_interview"
)
def test_interview_not_found(mock_fetch):

    mock_fetch.return_value = None

    result = fetch_saved_interview(1, 5)

    assert not result["success"]


@patch(
    "services.interview_history_service.delete_interview_session"
)
def test_delete_interview(mock_delete):

    mock_delete.return_value = True

    result = remove_interview(1, 5)

    assert result["success"]

    mock_delete.assert_called_once_with(1, 5)


@patch(
    "services.interview_history_service.delete_interview_session"
)
def test_delete_missing_interview(mock_delete):

    mock_delete.return_value = False

    result = remove_interview(1, 5)

    assert not result["success"]