
CAREER_GAP_VERSION = "1.0"


# Normalize recognized skills
def normalize_skills(values):

    if not isinstance(values, list):
        return []

    return sorted({
        value.strip()
        for value in values
        if isinstance(value, str)
        and value.strip()
    })


# Calculate skill coverage
def calculate_skill_coverage(matched, missing):

    matched_count = len(matched)

    missing_count = len(missing)

    total = matched_count + missing_count

    if total == 0:

        return {
            "matched_count": 0,
            "missing_count": 0,
            "total_skills": 0,
            "coverage": None,
            "gap_percentage": None
        }

    return {
        "matched_count": matched_count,
        "missing_count": missing_count,
        "total_skills": total,
        "coverage": round(
            matched_count / total * 100,
            2
        ),
        "gap_percentage": round(
            missing_count / total * 100,
            2
        )
    }


# Classify recognized skill coverage
def classify_skill_coverage(score):

    if score is None:
        return "Insufficient skill information"

    if score >= 80:
        return "Strong recognized alignment"

    if score >= 60:
        return "Moderate recognized alignment"

    if score >= 40:
        return "Developing recognized alignment"

    return "Significant development opportunities"


# Generate suggested learning priorities
def build_learning_priorities(
    technical_gaps,
    professional_gaps
):

    priorities = []

    technical_set = set(technical_gaps)

    for skill in technical_gaps:

        priorities.append({
            "skill": skill,
            "category": "Technical",
            "priority": "High",
            "recommendation": (
                "Review your current understanding "
                "and build practical experience "
                "through exercises or projects."
            )
        })

    for skill in professional_gaps:

        if skill in technical_set:
            continue

        priorities.append({
            "skill": skill,
            "category": "Professional",
            "priority": "Medium",
            "recommendation": (
                "Develop this ability through "
                "practical activities, collaboration "
                "and measurable self-assessment."
            )
        })

    return priorities


# Generate complete career gap analysis
def analyze_career_gaps(match_result):

    if not isinstance(match_result, dict):

        return {
            "success": False,
            "message": "Valid job comparison required."
        }

    if not match_result.get("success"):

        return {
            "success": False,
            "message": "Completed job comparison required."
        }

    overall = match_result.get("overall") or {}

    technical = match_result.get("technical") or {}

    soft = match_result.get("soft") or {}

    matched = normalize_skills(
        overall.get("matched_skills", [])
    )

    missing = normalize_skills(
        overall.get("missing_skills", [])
    )

    matched_set = set(matched)

    missing = [
        skill for skill in missing
        if skill not in matched_set
    ]

    missing_set = set(missing)

    technical_gaps = [
        skill
        for skill in normalize_skills(
            technical.get("missing_skills", [])
        )
        if skill in missing_set
    ]

    professional_gaps = [
        skill
        for skill in normalize_skills(
            soft.get("missing_skills", [])
        )
        if skill in missing_set
        and skill not in technical_gaps
    ]

    classified = set(
        technical_gaps + professional_gaps
    )

    other_gaps = [
        skill
        for skill in missing
        if skill not in classified
    ]

    metrics = calculate_skill_coverage(
        matched,
        missing
    )

    priorities = build_learning_priorities(
        technical_gaps,
        professional_gaps
    )

    for skill in other_gaps:

        priorities.append({
            "skill": skill,
            "category": "Unclassified",
            "priority": "Review",
            "recommendation": (
                "Review the original job description "
                "and confirm whether this skill "
                "requires further learning."
            )
        })

    return {
        "success": True,
        "version": CAREER_GAP_VERSION,
        "job_title": match_result.get(
            "job_title",
            "Target opportunity"
        ),
        "company": match_result.get(
            "company",
            "Not specified"
        ),
        "metrics": metrics,
        "rating": classify_skill_coverage(
            metrics["coverage"]
        ),
        "matched_skills": matched,
        "missing_skills": missing,
        "technical_gaps": technical_gaps,
        "professional_gaps": professional_gaps,
        "other_gaps": other_gaps,
        "priorities": priorities,
        "disclaimer": (
            "Potential gaps are skills not detected "
            "in the saved resume. They do not prove "
            "that the candidate lacks those abilities. "
            "Learning priorities are initial suggestions, "
            "not verified employer requirements."
        )
    }
