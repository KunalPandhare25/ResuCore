from copy import deepcopy
from uuid import uuid4
import time


MAX_ANSWER_LENGTH = 4000


# Create a new interview session
def create_interview_session(response):

    if not response.get("success"):

        raise ValueError(
            "Valid interview questions are required."
        )

    configuration = response.get(
        "configuration", {}
    )

    questions = response.get(
        "data", {}
    ).get("questions", [])

    if not questions:

        raise ValueError(
            "No interview questions available."
        )

    return {
        "session_id": uuid4().hex,
        "configuration": deepcopy(configuration),
        "questions": deepcopy(questions),
        "current_index": 0,
        "answers": [],
        "status": "active",
        "started_at": time.time(),
        "completed_at": None
    }


# Retrieve the current interview question
def get_current_question(session):

    if session["status"] != "active":
        return None

    index = session["current_index"]

    if index >= len(session["questions"]):
        return None

    return session["questions"][index]


# Move to the next question
def advance_question(session):

    session["current_index"] += 1

    if session["current_index"] >= len(
        session["questions"]
    ):

        session["status"] = "completed"

        session["completed_at"] = time.time()


# Submit an interview answer
def submit_interview_answer(session, answer):

    question = get_current_question(session)

    if question is None:

        raise ValueError(
            "No active interview question."
        )

    if not isinstance(answer, str):

        raise ValueError(
            "Invalid interview answer."
        )

    answer = answer.strip()

    if not answer:

        raise ValueError(
            "Please enter your answer."
        )

    if len(answer) > MAX_ANSWER_LENGTH:

        raise ValueError(
            "Your answer exceeds the allowed length."
        )

    session["answers"].append({

        "question_number": question["question_number"],

        "answer": answer,

        "status": "answered",

        "evaluation": None
    })

    advance_question(session)

    return session


# Skip an interview question
def skip_interview_question(session):

    question = get_current_question(session)

    if question is None:

        raise ValueError(
            "No active interview question."
        )

    session["answers"].append({

        "question_number": question["question_number"],

        "answer": None,

        "status": "skipped",

        "evaluation": None
    })

    advance_question(session)

    return session


# Abandon an active interview
def abandon_interview(session):

    if session["status"] != "active":

        raise ValueError(
            "No active interview session."
        )

    session["status"] = "abandoned"

    session["completed_at"] = time.time()

    return session


# Calculate interview progress
def get_interview_statistics(session):

    total = len(session["questions"])

    answered = sum(
        item["status"] == "answered"
        for item in session["answers"]
    )

    skipped = sum(
        item["status"] == "skipped"
        for item in session["answers"]
    )

    evaluated = [

        item["evaluation"]

        for item in session["answers"]

        if item["evaluation"] is not None
    ]

    overall_score = (

        round(
            sum(
                item["overall_score"]
                for item in evaluated
            ) / len(evaluated),
            1
        )

        if evaluated else None
    )

    finished_at = (

        session["completed_at"]

        if session["completed_at"] is not None

        else time.time()
    )

    duration = max(
        0,
        int(finished_at - session["started_at"])
    )

    return {

        "total_questions": total,

        "answered": answered,

        "skipped": skipped,

        "remaining": total - answered - skipped,

        "evaluated": len(evaluated),

        "progress": round(
            (answered + skipped) / total * 100,
            1
        ) if total else 0,

        "duration_seconds": duration,

        "overall_score": overall_score
    }