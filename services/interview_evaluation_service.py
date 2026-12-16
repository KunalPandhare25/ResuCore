import json

from services.ai_service import generate_ai_content

from utils.ai_prompts import build_ai_prompt

from utils.ai_config import AIConfig

from services.interview_session_service import (
    MAX_ANSWER_LENGTH
)


EVALUATION_VERSION = "1.0"


SCORE_WEIGHTS = {
    "relevance": 30,
    "accuracy": 35,
    "completeness": 25,
    "clarity": 10
}


# Calculate weighted answer score
def calculate_answer_score(scores):

    if not isinstance(scores, dict):

        raise ValueError(
            "Invalid evaluation scores."
        )

    total = 0

    for dimension, weight in SCORE_WEIGHTS.items():

        score = scores.get(dimension)

        if (
            type(score) is not int
            or score < 0
            or score > 10
        ):

            raise ValueError(
                f"Invalid {dimension} score."
            )

        total += score / 10 * weight

    return round(total, 1)


# Classify answer performance
def classify_answer_score(score):

    if score >= 85:
        return "Excellent answer"

    if score >= 70:
        return "Good answer"

    if score >= 50:
        return "Developing answer"

    return "Needs improvement"


# Prepare limited evaluation context
def prepare_evaluation_payload(
    configuration,
    question,
    answer
):

    if not isinstance(answer, str):

        raise ValueError(
            "Invalid candidate answer."
        )

    answer = answer.strip()

    if not answer:

        raise ValueError(
            "Candidate answer is required."
        )

    if len(answer) > MAX_ANSWER_LENGTH:

        raise ValueError(
            "Candidate answer is too long."
        )

    return {

        "target_role": configuration["target_role"],

        "difficulty": configuration["difficulty"],

        "category": question["category"],

        "question": question["question"],

        "expected_topics": question["expected_topics"],

        "evaluation_guidance": (
            question["evaluation_guidance"]
        ),

        "candidate_answer": answer
    }


# Validate structured AI response
def validate_evaluation_response(content):

    if isinstance(content, str):

        try:

            content = json.loads(content)

        except json.JSONDecodeError:

            raise ValueError(
                "Invalid AI evaluation JSON."
            )

    if not isinstance(content, dict):

        raise ValueError(
            "Invalid AI evaluation response."
        )

    text_fields = [
        "assessment",
        "improved_answer"
    ]

    list_fields = [
        "strengths",
        "improvements",
        "missing_topics",
        "learning_recommendations"
    ]

    validated = {}

    for field in text_fields:

        value = content.get(field)

        if (
            not isinstance(value, str)
            or not value.strip()
            or len(value) > 6000
        ):

            raise ValueError(
                f"Invalid evaluation field: {field}."
            )

        validated[field] = value.strip()

    for field in list_fields:

        value = content.get(field)

        if (
            not isinstance(value, list)
            or len(value) > 5
        ):

            raise ValueError(
                f"Invalid evaluation list: {field}."
            )

        if any(

            not isinstance(item, str)
            or not item.strip()
            or len(item) > 1500

            for item in value
        ):

            raise ValueError(
                f"Invalid evaluation items: {field}."
            )

        validated[field] = [
            item.strip()
            for item in value
        ]

    scores = content.get("scores")

    overall_score = calculate_answer_score(scores)

    validated["scores"] = {

        dimension: scores[dimension]

        for dimension in SCORE_WEIGHTS
    }

    validated["overall_score"] = overall_score

    validated["rating"] = classify_answer_score(
        overall_score
    )

    return validated


# Generate AI interview answer evaluation
def evaluate_interview_answer(
    payload,
    consent=False
):

    if consent is not True:

        return {
            "success": False,
            "message": (
                "Consent is required before AI evaluation."
            )
        }

    if not isinstance(payload, dict):

        return {
            "success": False,
            "message": "Invalid evaluation payload."
        }

    try:

        answer = payload.get("candidate_answer")

        if (
            not isinstance(answer, str)
            or not answer.strip()
            or len(answer) > MAX_ANSWER_LENGTH
        ):

            raise ValueError(
                "A valid candidate answer is required."
            )

        prompt = build_ai_prompt(
            "interview_evaluation",
            payload
        )

        if len(prompt) > AIConfig.MAX_INPUT_CHARACTERS:

            raise ValueError(
                "Evaluation input is too large."
            )

        response = generate_ai_content(

            prompt,

            consent=consent,

            task="interview_evaluation"
        )

        if not response["success"]:
            return response

        evaluation = validate_evaluation_response(
            response["content"]
        )

        return {

            "success": True,

            "task": "interview_evaluation",

            "version": EVALUATION_VERSION,

            "provider": response.get("provider"),

            "model": response.get("model"),

            "usage": response.get("usage"),

            "data": evaluation,

            "message": (
                "Interview answer evaluated successfully."
            )
        }

    except ValueError as error:

        return {
            "success": False,
            "message": str(error)
        }

    except Exception:

        return {
            "success": False,
            "message": (
                "Unable to evaluate the interview answer."
            )
        }