REALITY_CHECK_VERSION = "1.0"

REALITY_WEIGHTS = {
    "skill_alignment": 0.40,
    "technical_understanding": 0.20,
    "project_preparation": 0.20,
    "interview_preparation": 0.10,
    "learning_consistency": 0.10
}

TARGET_TIMELINES = (4, 8, 12, 24, 48)

CAREER_GOALS = (
    "Entry-level employment",
    "Internship",
    "Career transition",
    "Professional skill development",
    "Advanced role preparation"
)

ASSESSMENT_LABELS = {
    0: "Not started",
    1: "Beginner",
    2: "Basic understanding",
    3: "Developing practical ability",
    4: "Comfortable",
    5: "Confident"
}


# Validate assessment rating
def validate_rating(value):

    if type(value) is not int or not 0 <= value <= 5:

        raise ValueError(
            "Assessment ratings must be between 0 and 5."
        )

    return value


# Convert rating into percentage
def rating_to_percentage(value):

    return validate_rating(value) * 20


# Normalize available assessment weights
def calculate_weighted_score(dimensions, weights):

    available = {}

    for key, weight in weights.items():

        value = dimensions.get(key)

        if value is None:
            continue

        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not 0 <= value <= 100
        ):

            raise ValueError(
                "Invalid assessment dimension."
            )

        available[key] = value

    if len(available) < 2:
        return None

    total_weight = sum(
        weights[key]
        for key in available
    )

    score = sum(
        value * weights[key]
        for key, value in available.items()
    ) / total_weight

    return round(score, 2)


# Validate career expectations
def validate_career_expectations(
    goal,
    target_weeks,
    weekly_hours
):

    if goal not in CAREER_GOALS:

        raise ValueError(
            "Invalid career goal."
        )

    if (
        type(target_weeks) is not int
        or target_weeks not in TARGET_TIMELINES
    ):

        raise ValueError(
            "Invalid target timeline."
        )

    if (
        type(weekly_hours) is not int
        or not 1 <= weekly_hours <= 40
    ):

        raise ValueError(
            "Weekly learning hours must be between 1 and 40."
        )


# Classify current preparation
def classify_reality_score(score):

    if score is None:
        return "Insufficient information"

    if score >= 80:
        return "Strong preparation foundation"

    if score >= 60:
        return "Developing preparation foundation"

    if score >= 40:
        return "Further preparation recommended"

    return "Foundational development recommended"


# Build career preparation observations
def build_reality_observations(
    dimensions,
    missing_skills,
    target_weeks,
    weekly_hours
):

    observations = []

    if dimensions["skill_alignment"] is None:

        observations.append({
            "title": "Limited skill evidence",
            "level": "review",
            "description": (
                "There is insufficient recognized skill "
                "information to evaluate technical alignment."
            )
        })

    elif dimensions["skill_alignment"] < 50:

        observations.append({
            "title": "Technical alignment needs attention",
            "level": "high",
            "description": (
                "Review the target job requirements and "
                "confirm which undetected skills need development."
            )
        })

    if dimensions["technical_understanding"] < 60:

        observations.append({
            "title": "Strengthen technical foundations",
            "level": "high",
            "description": (
                "Build stronger conceptual understanding "
                "before progressing to advanced topics."
            )
        })

    if dimensions["project_preparation"] < 60:

        observations.append({
            "title": "Build practical project evidence",
            "level": "high",
            "description": (
                "Develop or improve practical projects "
                "that demonstrate relevant abilities."
            )
        })

    if dimensions["interview_preparation"] < 60:

        observations.append({
            "title": "Improve interview preparation",
            "level": "medium",
            "description": (
                "Practice explaining technical concepts "
                "and discussing project implementation."
            )
        })

    if dimensions["learning_consistency"] < 60:

        observations.append({
            "title": "Establish a consistent learning routine",
            "level": "medium",
            "description": (
                "Create manageable weekly goals and "
                "review your learning progress regularly."
            )
        })

    if target_weeks <= 8 and missing_skills:

        observations.append({
            "title": "Review the target timeline",
            "level": "review",
            "description": (
                "Your timeline is relatively short. "
                "Prioritize essential development needs "
                "and reassess progress before setting deadlines."
            )
        })

    if weekly_hours <= 3:

        observations.append({
            "title": "Limited weekly learning budget",
            "level": "review",
            "description": (
                "Focus on a small number of learning goals "
                "within your available weekly study time."
            )
        })

    if not observations:

        observations.append({
            "title": "Maintain and demonstrate preparation",
            "level": "positive",
            "description": (
                "Continue strengthening your abilities "
                "and validating them through practical work."
            )
        })

    return observations


# Analyze career expectations
def analyze_reality_check(
    gap_result,
    goal,
    target_weeks,
    weekly_hours,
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
            "message": "Valid assessment ratings required."
        }

    try:

        validate_career_expectations(
            goal,
            target_weeks,
            weekly_hours
        )

        dimensions = {
            "skill_alignment": (
                gap_result["metrics"]["coverage"]
            ),
            "technical_understanding": (
                rating_to_percentage(
                    ratings["technical_understanding"]
                )
            ),
            "project_preparation": (
                rating_to_percentage(
                    ratings["project_preparation"]
                )
            ),
            "interview_preparation": (
                rating_to_percentage(
                    ratings["interview_preparation"]
                )
            ),
            "learning_consistency": (
                rating_to_percentage(
                    ratings["learning_consistency"]
                )
            )
        }

        score = calculate_weighted_score(
            dimensions,
            REALITY_WEIGHTS
        )

    except (ValueError, KeyError, TypeError) as error:

        return {
            "success": False,
            "message": f"Invalid assessment: {error}"
        }

    missing_skills = gap_result.get(
        "missing_skills",
        []
    )

    observations = build_reality_observations(
        dimensions,
        missing_skills,
        target_weeks,
        weekly_hours
    )

    return {
        "success": True,
        "version": REALITY_CHECK_VERSION,
        "assessment_type": "reality_check",
        "job_title": gap_result.get(
            "job_title",
            "Target role"
        ),
        "company": gap_result.get(
            "company",
            "Not specified"
        ),
        "goal": goal,
        "score": score,
        "rating": classify_reality_score(score),
        "dimensions": dimensions,
        "weights": REALITY_WEIGHTS,
        "evaluation_type": (
            "full"
            if all(
                value is not None
                for value in dimensions.values()
            )
            else "partial"
        ),
        "timeline": {
            "target_weeks": target_weeks,
            "weekly_hours": weekly_hours,
            "total_learning_hours": (
                target_weeks * weekly_hours
            )
        },
        "matched_skills": gap_result.get(
            "matched_skills",
            []
        ),
        "missing_skills": missing_skills,
        "observations": observations,
        "disclaimer": (
            "This assessment combines recognized resume "
            "skills and self-reported preparation. "
            "It is not an aptitude test, a verified technical "
            "assessment or a prediction of career success."
        )
    }