from statistics import mean


# Create a comparable interview group
def get_interview_group(record):

    return (

        record["target_role"].strip().casefold(),

        record["interview_type"],

        record["difficulty"],

        record["question_count"]
    )


# Check complete evaluation coverage
def is_comparable_interview(record):

    return (

        record["status"] == "completed"

        and record["question_count"] > 0

        and record["evaluated_count"] == (
            record["question_count"]
        )

        and record["average_score"] is not None
    )


# Calculate interview history statistics
def build_interview_history_statistics(records):

    completed = sum(

        record["status"] == "completed"

        for record in records
    )

    fully_evaluated = sum(

        is_comparable_interview(record)

        for record in records
    )

    answered = sum(

        record["answered_count"]

        for record in records
    )

    evaluated = sum(

        record["evaluated_count"]

        for record in records
    )

    return {

        "total_interviews": len(records),

        "completed_interviews": completed,

        "fully_evaluated_interviews": fully_evaluated,

        "answered_questions": answered,

        "evaluated_answers": evaluated
    }


# Build comparable performance trends
def build_interview_progress(
    records,
    reference
):

    group = get_interview_group(
        reference
    )

    comparable = [

        record

        for record in records

        if get_interview_group(record) == group

        and is_comparable_interview(record)
    ]

    comparable.sort(

        key=lambda item: (

            item["completed_at"],

            item["history_id"]
        )
    )

    if not comparable:

        return {

            "attempts": [],

            "total_attempts": 0,

            "first_score": None,

            "latest_score": None,

            "best_score": None,

            "average_score": None,

            "recent_change": None,

            "overall_change": None
        }

    scores = [

        float(record["average_score"])

        for record in comparable
    ]

    first_score = scores[0]

    latest_score = scores[-1]

    recent_change = (

        round(latest_score - scores[-2], 1)

        if len(scores) >= 2

        else None
    )

    overall_change = (

        round(latest_score - first_score, 1)

        if len(scores) >= 2

        else None
    )

    attempts = []

    for index, record in enumerate(
        comparable,
        start=1
    ):

        attempts.append({

            "attempt_number": index,

            "history_id": record["history_id"],

            "date": record["completed_at"],

            "score": float(record["average_score"])
        })

    return {

        "attempts": attempts,

        "total_attempts": len(attempts),

        "first_score": first_score,

        "latest_score": latest_score,

        "best_score": max(scores),

        "average_score": round(mean(scores), 1),

        "recent_change": recent_change,

        "overall_change": overall_change
    }