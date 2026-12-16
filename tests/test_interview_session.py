import pytest

from services.interview_session_service import (
    create_interview_session,
    get_current_question,
    submit_interview_answer,
    skip_interview_question,
    abandon_interview,
    get_interview_statistics
)


@pytest.fixture
def session():

    response = {

        "success": True,

        "configuration": {
            "target_role": "Python Developer",
            "question_count": 2
        },

        "data": {

            "questions": [

                {
                    "question_number": 1,
                    "question": "What is Python?"
                },

                {
                    "question_number": 2,
                    "question": "What is a tuple?"
                }
            ]
        }
    }

    return create_interview_session(response)


def test_create_session(session):

    assert session["status"] == "active"

    assert session["current_index"] == 0

    assert len(session["questions"]) == 2


def test_current_question(session):

    question = get_current_question(session)

    assert question["question_number"] == 1


def test_submit_answer(session):

    submit_interview_answer(
        session,
        "Python is a programming language."
    )

    assert session["current_index"] == 1

    assert session["answers"][0]["status"] == "answered"


def test_empty_answer(session):

    with pytest.raises(ValueError):

        submit_interview_answer(session, " ")


def test_long_answer(session):

    with pytest.raises(ValueError):

        submit_interview_answer(
            session,
            "a" * 4001
        )


def test_skip_question(session):

    skip_interview_question(session)

    assert session["current_index"] == 1

    assert session["answers"][0]["status"] == "skipped"


def test_complete_interview(session):

    submit_interview_answer(
        session,
        "Python is a programming language."
    )

    skip_interview_question(session)

    assert session["status"] == "completed"

    assert session["completed_at"] is not None


def test_no_question_after_completion(session):

    skip_interview_question(session)

    skip_interview_question(session)

    assert get_current_question(session) is None


def test_submit_after_completion(session):

    skip_interview_question(session)

    skip_interview_question(session)

    with pytest.raises(ValueError):

        submit_interview_answer(session, "Answer")


def test_abandon_interview(session):

    abandon_interview(session)

    assert session["status"] == "abandoned"

    assert get_current_question(session) is None


def test_interview_statistics(session):

    submit_interview_answer(
        session,
        "Python is a programming language."
    )

    stats = get_interview_statistics(session)

    assert stats["answered"] == 1

    assert stats["remaining"] == 1

    assert stats["progress"] == 50


def test_unevaluated_interview_score(session):

    skip_interview_question(session)

    stats = get_interview_statistics(session)

    assert stats["overall_score"] is None


def test_evaluated_interview_score(session):

    submit_interview_answer(session, "Answer 1")

    submit_interview_answer(session, "Answer 2")

    session["answers"][0]["evaluation"] = {
        "overall_score": 80
    }

    session["answers"][1]["evaluation"] = {
        "overall_score": 60
    }

    stats = get_interview_statistics(session)

    assert stats["overall_score"] == 70

    assert stats["evaluated"] == 2