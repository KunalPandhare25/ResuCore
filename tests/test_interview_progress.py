from datetime import datetime

import pytest

from services.interview_progress_service import (
    get_interview_group,
    is_comparable_interview,
    build_interview_history_statistics,
    build_interview_progress
)


# Create sample interview record
def make_record(
    history_id,
    score,
    evaluated=5,
    role="Python Developer",
    difficulty="Beginner",
    status="completed"
):

    return {

        "history_id": history_id,

        "target_role": role,

        "interview_type": "Technical",

        "difficulty": difficulty,

        "status": status,

        "question_count": 5,

        "answered_count": 5,

        "evaluated_count": evaluated,

        "average_score": score,

        "completed_at": datetime(
            2026, 12, history_id
        )
    }


@pytest.fixture
def records():

    return [

        make_record(1, 50),

        make_record(2, 65),

        make_record(3, 80)
    ]


def test_comparable_interview():

    assert is_comparable_interview(
        make_record(1, 80)
    )


def test_partial_evaluation():

    assert not is_comparable_interview(

        make_record(
            1,
            80,
            evaluated=2
        )
    )


def test_abandoned_interview():

    assert not is_comparable_interview(

        make_record(

            1,

            80,

            status="abandoned"
        )
    )


def test_normalized_group():

    first = make_record(

        1,

        70,

        role="Python Developer"
    )

    second = make_record(

        2,

        80,

        role=" python developer "
    )

    assert get_interview_group(first) == (
        get_interview_group(second)
    )


def test_history_statistics(records):

    result = build_interview_history_statistics(
        records
    )

    assert result["total_interviews"] == 3

    assert result["fully_evaluated_interviews"] == 3

    assert result["evaluated_answers"] == 15


def test_progress_scores(records):

    result = build_interview_progress(

        records,

        records[0]
    )

    assert result["first_score"] == 50

    assert result["latest_score"] == 80

    assert result["best_score"] == 80

    assert result["average_score"] == 65


def test_progress_change(records):

    result = build_interview_progress(

        records,

        records[0]
    )

    assert result["recent_change"] == 15

    assert result["overall_change"] == 30


def test_different_role_excluded(records):

    records.append(

        make_record(

            4,

            100,

            role="Java Developer"
        )
    )

    result = build_interview_progress(

        records,

        records[0]
    )

    assert result["total_attempts"] == 3


def test_different_difficulty_excluded(records):

    records.append(

        make_record(

            4,

            100,

            difficulty="Advanced"
        )
    )

    result = build_interview_progress(

        records,

        records[0]
    )

    assert result["total_attempts"] == 3


def test_single_attempt():

    record = make_record(1, 70)

    result = build_interview_progress(

        [record],

        record
    )

    assert result["overall_change"] is None


def test_no_comparable_attempts():

    record = make_record(

        1,

        80,

        evaluated=2
    )

    result = build_interview_progress(

        [record],

        record
    )

    assert result["total_attempts"] == 0

    assert result["latest_score"] is None


def test_negative_progress():

    records = [

        make_record(1, 80),

        make_record(2, 60)
    ]

    result = build_interview_progress(

        records,

        records[0]
    )

    assert result["recent_change"] == -20