import json
import re

from pathlib import Path
from functools import lru_cache

CAREER_PATH_VERSION = "1.0"

BASE_DIR = Path(__file__).resolve().parent.parent

CAREER_ROLES_PATH = BASE_DIR / "data" / "career_roles.json"

CAREER_WEIGHTS = {
    "technical": 0.45,
    "professional": 0.15,
    "interests": 0.30,
    "preferences": 0.10
}

CAREER_INTERESTS = (
    "Software Development",
    "Artificial Intelligence",
    "Data Analysis",
    "Cybersecurity",
    "Cloud Computing",
    "Automation",
    "Research and Discovery",
    "Investigating Problems",
    "Solving Complex Problems",
    "Business and Strategy",
    "Product Development",
    "Design and Creativity"
)

WORK_PREFERENCES = (
    "Writing Code",
    "Building Products",
    "Analyzing Data",
    "Analyzing Systems",
    "Researching Solutions",
    "Presenting Findings",
    "Making Decisions",
    "Collaborating with Teams",
    "Working Independently"
)

SKILL_ALIASES = {
    "reactjs": "react",
    "nodejs": "node",
    "restapis": "restapi",
    "restfulapi": "restapi",
    "restfulapis": "restapi",
    "postgres": "postgresql",
    "genai": "generativeai",
    "naturallanguageprocessing": "nlp"
}


# Normalize skill names
def normalize_value(value):

    if not isinstance(value, str):
        return ""

    normalized = re.sub(
        r"[\s._/-]+",
        "",
        value.casefold().strip()
    )

    return SKILL_ALIASES.get(
        normalized,
        normalized
    )


# Load career knowledge base
@lru_cache(maxsize=1)
def load_career_roles():

    with open(
        CAREER_ROLES_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        roles = json.load(file)

    if not isinstance(roles, list) or not roles:

        raise ValueError(
            "Invalid career knowledge base."
        )

    return roles


# Compare two collections
def compare_indicators(
    candidate_values,
    role_values,
    available=True
):

    candidate = {
        normalize_value(value)
        for value in candidate_values
        if normalize_value(value)
    }

    required = {
        normalize_value(value): value
        for value in role_values
        if normalize_value(value)
    }

    matched = [
        label
        for key, label in required.items()
        if key in candidate
    ]

    missing = [
        label
        for key, label in required.items()
        if key not in candidate
    ]

    percentage = (
        round(
            len(matched) / len(required) * 100,
            2
        )
        if required and available
        else None
    )

    return {
        "matched": matched,
        "missing": missing,
        "matched_count": len(matched),
        "total_indicators": len(required),
        "score": percentage
    }


# Calculate weighted alignment
def calculate_career_alignment(dimensions):

    available = {
        key: value
        for key, value in dimensions.items()
        if (
            key in CAREER_WEIGHTS
            and value is not None
        )
    }

    if len(available) < 2:

        return None

    total_weight = sum(
        CAREER_WEIGHTS[key]
        for key in available
    )

    score = sum(
        value * CAREER_WEIGHTS[key]
        for key, value in available.items()
    ) / total_weight

    return round(score, 2)


# Classify career alignment
def classify_career_alignment(score):

    if score is None:
        return "Insufficient information"

    if score >= 80:
        return "Strong alignment"

    if score >= 60:
        return "Promising alignment"

    if score >= 40:
        return "Developing alignment"

    return "Exploratory career path"


# Prepare candidate information
def prepare_career_profile(
    analysis,
    interests,
    preferences
):

    if not isinstance(analysis, dict):

        raise ValueError(
            "Valid resume analysis required."
        )

    if not analysis.get("success"):

        raise ValueError(
            "Completed resume analysis required."
        )

    if not isinstance(interests, list):

        raise ValueError(
            "Invalid career interests."
        )

    if not isinstance(preferences, list):

        raise ValueError(
            "Invalid work preferences."
        )

    if any(
        item not in CAREER_INTERESTS
        for item in interests
    ):

        raise ValueError(
            "Unsupported career interest."
        )

    if any(
        item not in WORK_PREFERENCES
        for item in preferences
    ):

        raise ValueError(
            "Unsupported work preference."
        )

    return {
        "technical_skills": (
            analysis.get("technical_skills") or []
        ),

        "professional_skills": (
            analysis.get("soft_skills") or []
        ),

        "interests": list(
            dict.fromkeys(interests)
        ),

        "preferences": list(
            dict.fromkeys(preferences)
        )
    }


# Evaluate one career role
def evaluate_career_role(profile, role):

    technical = compare_indicators(
        profile["technical_skills"],
        role["technical_skills"]
    )

    professional = compare_indicators(
        profile["professional_skills"],
        role["professional_skills"],
        available=bool(
            profile["professional_skills"]
        )
    )

    interests = compare_indicators(
        profile["interests"],
        role["interests"],
        available=bool(profile["interests"])
    )

    preferences = compare_indicators(
        profile["preferences"],
        role["work_preferences"],
        available=bool(profile["preferences"])
    )

    dimensions = {
        "technical": technical["score"],
        "professional": professional["score"],
        "interests": interests["score"],
        "preferences": preferences["score"]
    }

    score = calculate_career_alignment(
        dimensions
    )

    available_dimensions = sum(
        value is not None
        for value in dimensions.values()
    )

    return {
        "role_id": role["id"],
        "title": role["title"],
        "domain": role["domain"],
        "description": role["description"],
        "score": score,
        "rating": classify_career_alignment(score),
        "available_dimensions": available_dimensions,
        "evaluation_type": (
            "full"
            if available_dimensions == 4
            else "partial"
            if score is not None
            else "insufficient"
        ),
        "dimensions": dimensions,
        "technical": technical,
        "professional": professional,
        "interests": interests,
        "preferences": preferences,
        "responsibilities": role["responsibilities"],
        "portfolio_idea": role["portfolio_idea"]
    }


# Rank career directions
def predict_career_paths(profile, limit=5):

    if not isinstance(profile, dict):

        return {
            "success": False,
            "message": "Valid career profile required."
        }

    required_fields = {
        "technical_skills",
        "professional_skills",
        "interests",
        "preferences"
    }

    if not required_fields.issubset(profile):

        return {
            "success": False,
            "message": "Career profile is incomplete."
        }

    if type(limit) is not int or not 1 <= limit <= 12:

        return {
            "success": False,
            "message": "Invalid recommendation limit."
        }

    roles = load_career_roles()

    results = [
        evaluate_career_role(profile, role)
        for role in roles
    ]

    results.sort(
        key=lambda item: (
            item["score"] is not None,
            item["score"] or 0,
            item["dimensions"]["technical"] or 0
        ),
        reverse=True
    )

    return {
        "success": True,
        "version": CAREER_PATH_VERSION,
        "total_roles_evaluated": len(roles),
        "recommendations": results[:limit],
        "profile": profile,
        "weights": CAREER_WEIGHTS,
        "disclaimer": (
            "Career alignment scores are exploratory "
            "estimates based on recognized skills and "
            "self-reported preferences. They are not "
            "aptitude tests, hiring probabilities "
            "or guarantees of career suitability."
        )
    }