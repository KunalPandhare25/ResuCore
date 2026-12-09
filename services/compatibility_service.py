
import math


COMPATIBILITY_VERSION = "1.0"

ENGINE_WEIGHTS = {
    "keyword": 0.50,
    "lexical": 0.20,
    "semantic": 0.30
}

ENGINE_LABELS = {
    "keyword": "Keyword matching",
    "lexical": "Lexical similarity",
    "semantic": "Semantic similarity"
}


# Validate individual engine scores
def is_valid_score(value):

    if isinstance(value, bool):
        return False

    if not isinstance(value, (int, float)):
        return False

    return (
        math.isfinite(value)
        and 0 <= value <= 100
    )


# Classify overall compatibility
def classify_compatibility(score):

    if score is None:
        return "Insufficient information"

    if score >= 80:
        return "Strong compatibility"

    if score >= 60:
        return "Moderate compatibility"

    if score >= 40:
        return "Developing compatibility"

    return "Limited compatibility"


# Retrieve successful engine score
def get_engine_score(engine):

    if not engine or not engine.get("success"):
        return None

    return engine.get("score")


# Calculate weighted compatibility
def calculate_compatibility(
    keyword_score,
    lexical_score,
    semantic_score
):

    scores = {
        "keyword": keyword_score,
        "lexical": lexical_score,
        "semantic": semantic_score
    }

    available = {

        name: score

        for name, score in scores.items()

        if is_valid_score(score)
    }

    total_weight = sum(

        ENGINE_WEIGHTS[name]

        for name in available
    )

    sufficient = len(available) >= 2

    breakdown = []

    for name, original_weight in ENGINE_WEIGHTS.items():

        score = available.get(name)

        effective_weight = (

            original_weight / total_weight

            if sufficient and name in available

            else 0
        )

        contribution = (

            score * effective_weight

            if score is not None

            else 0
        )

        breakdown.append({
            "engine": name,
            "label": ENGINE_LABELS[name],
            "score": score,
            "original_weight": original_weight,
            "effective_weight": round(
                effective_weight, 6
            ),
            "contribution": round(
                contribution, 4
            ),
            "available": name in available
        })

    final_score = (

        round(
            sum(
                available[name] * ENGINE_WEIGHTS[name]
                for name in available
            ) / total_weight,
            2
        )

        if sufficient

        else None
    )

    if not sufficient:

        evaluation_type = "insufficient"

    elif len(available) == 3:

        evaluation_type = "full"

    else:

        evaluation_type = "partial"

    return {
        "success": sufficient,
        "version": COMPATIBILITY_VERSION,
        "score": final_score,
        "rating": classify_compatibility(
            final_score
        ),
        "evaluation_type": evaluation_type,
        "available_engines": len(available),
        "total_engines": len(ENGINE_WEIGHTS),
        "breakdown": breakdown
    }


# Build skill gap intelligence
def build_skill_gap_intelligence(match_result):

    technical = match_result.get(
        "technical", {}
    )

    soft = match_result.get(
        "soft", {}
    )

    technical_gaps = technical.get(
        "missing_skills", []
    )

    soft_gaps = soft.get(
        "missing_skills", []
    )

    technical_count = technical.get(
        "job_skill_count", 0
    )

    soft_count = soft.get(
        "job_skill_count", 0
    )

    return {
        "technical_gaps": technical_gaps,
        "soft_gaps": soft_gaps,
        "technical_gap_count": len(
            technical_gaps
        ),
        "soft_gap_count": len(
            soft_gaps
        ),
        "total_gaps": len(
            set(technical_gaps + soft_gaps)
        ),
        "technical_gap_percentage": (
            round(
                len(technical_gaps)
                / technical_count * 100,
                1
            )
            if technical_count else None
        ),
        "soft_gap_percentage": (
            round(
                len(soft_gaps)
                / soft_count * 100,
                1
            )
            if soft_count else None
        )
    }


# Generate compatibility recommendations
def build_compatibility_recommendations(
    match_result,
    compatibility,
    gaps
):

    recommendations = []

    if compatibility["evaluation_type"] != "full":

        recommendations.append({
            "title": "Incomplete engine evaluation",
            "message": (
                "One or more matching engines "
                "were unavailable. Enable and "
                "verify all engines for a complete "
                "comparison."
            ),
            "priority": "medium"
        })

    if gaps["technical_gaps"]:

        recommendations.append({
            "title": "Review technical skill gaps",
            "message": (
                "Verify whether you possess these "
                "skills. Add genuine experience "
                "to your resume or consider "
                "relevant learning."
            ),
            "skills": gaps["technical_gaps"],
            "priority": "high"
        })

    if gaps["soft_gaps"]:

        recommendations.append({
            "title": "Demonstrate professional abilities",
            "message": (
                "Use genuine examples from projects, "
                "internships or work experience "
                "to demonstrate these abilities."
            ),
            "skills": gaps["soft_gaps"],
            "priority": "medium"
        })

    lexical = match_result.get(
        "lexical_similarity", {}
    )

    lexical_score = get_engine_score(lexical)

    if (
        is_valid_score(lexical_score)
        and lexical_score < 40
    ):

        recommendations.append({
            "title": "Review job-specific terminology",
            "message": (
                "Consider using relevant industry "
                "terminology from the job description "
                "where it accurately describes "
                "your experience."
            ),
            "priority": "medium"
        })

    semantic = match_result.get(
        "semantic_similarity", {}
    )

    semantic_score = get_engine_score(semantic)

    if (
        is_valid_score(semantic_score)
        and semantic_score < 50
    ):

        recommendations.append({
            "title": "Improve contextual relevance",
            "message": (
                "Highlight relevant projects, "
                "responsibilities and achievements "
                "that relate to the target role."
            ),
            "priority": "medium"
        })

    recommendations.append({
        "title": "Review complete job requirements",
        "message": (
            "Manually verify qualifications, "
            "experience, location, mandatory "
            "requirements and eligibility."
        ),
        "priority": "low"
    })

    priority_order = {
        "high": 0,
        "medium": 1,
        "low": 2
    }

    return sorted(
        recommendations,
        key=lambda item: (
            priority_order[item["priority"]]
        )
    )


# Generate complete compatibility intelligence
def build_compatibility_intelligence(
    match_result
):

    if not match_result or not match_result.get(
        "success"
    ):

        return {
            "success": False,
            "message": "Valid matching results required."
        }

    compatibility = calculate_compatibility(

        match_result.get("keyword_match"),

        get_engine_score(
            match_result.get("lexical_similarity")
        ),

        get_engine_score(
            match_result.get("semantic_similarity")
        )
    )

    gaps = build_skill_gap_intelligence(
        match_result
    )

    recommendations = (
        build_compatibility_recommendations(
            match_result,
            compatibility,
            gaps
        )
    )

    return {
        **compatibility,
        "skill_gaps": gaps,
        "recommendations": recommendations,
        "disclaimer": (
            "This is ResuCore's heuristic job "
            "compatibility estimate, not a "
            "verified hiring probability or "
            "eligibility assessment."
        )
    }
