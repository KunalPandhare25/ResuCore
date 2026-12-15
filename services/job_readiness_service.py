from services.reality_check_service import (
    rating_to_percentage,
    calculate_weighted_score
)

JOB_READINESS_VERSION = "1.0"

READINESS_WEIGHTS = {
    "skill_alignment": 0.35,
    "technical_understanding": 0.20,
    "project_evidence": 0.20,
    "interview_preparation": 0.15,
    "application_preparation": 0.10
}

READINESS_QUESTIONS = {
    "technical_understanding": (
        "How confidently can you explain the "
        "technical concepts required for this role?"
    ),
    "project_evidence": (
        "How well can your practical projects or "
        "experience demonstrate relevant abilities?"
    ),
    "interview_preparation": (
        "How prepared are you for technical, "
        "behavioral and problem-solving interviews?"
    ),
    "application_preparation": (
        "How prepared are your resume, portfolio, "
        "professional profile and application materials?"
    )
}


# Classify job preparation level
def classify_job_readiness(score):

    if score is None:
        return "Insufficient information"

    if score >= 85:
        return "Strong preparation indicators"

    if score >= 70:
        return "Promising preparation indicators"

    if score >= 50:
        return "Developing job preparation"

    return "Further preparation recommended"


# Build prioritized readiness recommendations
def build_readiness_priorities(dimensions):

    recommendations = {
        "skill_alignment": (
            "Review undetected job skills and "
            "identify genuine learning needs."
        ),
        "technical_understanding": (
            "Practice explaining relevant concepts "
            "and solving practical technical problems."
        ),
        "project_evidence": (
            "Build relevant projects with documented "
            "features, architecture and testing."
        ),
        "interview_preparation": (
            "Practice technical questions, project "
            "explanations and mock interviews."
        ),
        "application_preparation": (
            "Review your resume, portfolio, GitHub "
            "and professional application materials."
        )
    }

    priorities = []

    for key, value in dimensions.items():

        if value is None:

            level = "review"

        elif value < 40:

            level = "high"

        elif value < 70:

            level = "medium"

        else:

            level = "maintain"

        priorities.append({
            "dimension": key,
            "score": value,
            "priority": level,
            "recommendation": recommendations[key]
        })

    priority_order = {
        "high": 0,
        "medium": 1,
        "review": 2,
        "maintain": 3
    }

    priorities.sort(
        key=lambda item: (
            priority_order[item["priority"]],
            item["score"]
            if item["score"] is not None
            else 101
        )
    )

    return priorities


# Evaluate job readiness
def analyze_job_readiness(
    gap_result,
    ratings
):

    if (
        not isinstance(gap_result, dict)
        or not gap_result.get("success")
    ):

        return {
            "success": False,
            "message": "Valid career gap analysis required."
        }

    if not isinstance(ratings, dict):

        return {
            "success": False,
            "message": "Valid readiness ratings required."
        }

    try:

        dimensions = {
            "skill_alignment": (
                gap_result["metrics"]["coverage"]
            ),
            "technical_understanding": (
                rating_to_percentage(
                    ratings["technical_understanding"]
                )
            ),
            "project_evidence": (
                rating_to_percentage(
                    ratings["project_evidence"]
                )
            ),
            "interview_preparation": (
                rating_to_percentage(
                    ratings["interview_preparation"]
                )
            ),
            "application_preparation": (
                rating_to_percentage(
                    ratings["application_preparation"]
                )
            )
        }

        score = calculate_weighted_score(
            dimensions,
            READINESS_WEIGHTS
        )

    except (ValueError, KeyError, TypeError) as error:

        return {
            "success": False,
            "message": f"Invalid assessment: {error}"
        }

    return {
        "success": True,
        "version": JOB_READINESS_VERSION,
        "assessment_type": "job_readiness",
        "job_title": gap_result.get(
            "job_title",
            "Target role"
        ),
        "company": gap_result.get(
            "company",
            "Not specified"
        ),
        "score": score,
        "rating": classify_job_readiness(score),
        "dimensions": dimensions,
        "weights": READINESS_WEIGHTS,
        "evaluation_type": (
            "full"
            if all(
                value is not None
                for value in dimensions.values()
            )
            else "partial"
        ),
        "matched_skills": gap_result.get(
            "matched_skills",
            []
        ),
        "missing_skills": gap_result.get(
            "missing_skills",
            []
        ),
        "priorities": build_readiness_priorities(
            dimensions
        ),
        "disclaimer": (
            "The readiness score is an exploratory "
            "preparation indicator based partly on "
            "self-reported information. It does not "
            "establish job eligibility, hiring probability "
            "or professional competence."
        )
    }