import pytest

from services.career_path_service import (
    CAREER_WEIGHTS,
    normalize_value,
    load_career_roles,
    compare_indicators,
    calculate_career_alignment,
    classify_career_alignment,
    prepare_career_profile,
    evaluate_career_role,
    predict_career_paths
)


# Create sample candidate profile
def create_profile():

    return {
        "technical_skills": [
            "Python",
            "SQL",
            "React.js"
        ],
        "professional_skills": [
            "Communication",
            "Problem Solving"
        ],
        "interests": [
            "Artificial Intelligence",
            "Research and Discovery"
        ],
        "preferences": [
            "Researching Solutions",
            "Building Products"
        ]
    }


def test_career_weights():

    assert sum(
        CAREER_WEIGHTS.values()
    ) == pytest.approx(1.0)


def test_load_career_roles():

    assert len(load_career_roles()) == 12


def test_unique_career_ids():

    roles = load_career_roles()

    ids = [
        role["id"]
        for role in roles
    ]

    assert len(ids) == len(set(ids))


def test_normalized_skill():

    assert normalize_value(
        " React.js "
    ) == normalize_value("ReactJS")


def test_skill_alias():

    assert normalize_value(
        "REST APIs"
    ) == normalize_value("REST API")


def test_matching_indicators():

    result = compare_indicators(
        ["Python", "SQL"],
        ["Python", "SQL", "Docker"]
    )

    assert result["matched_count"] == 2

    assert result["score"] == 66.67


def test_missing_indicator():

    result = compare_indicators(
        ["Python"],
        ["Python", "Docker"]
    )

    assert result["missing"] == ["Docker"]


def test_unavailable_dimension():

    result = compare_indicators(
        [],
        ["Communication"],
        available=False
    )

    assert result["score"] is None


def test_full_alignment():

    result = calculate_career_alignment({
        "technical": 70,
        "professional": 80,
        "interests": 100,
        "preferences": 75
    })

    assert result == 81


def test_partial_alignment():

    result = calculate_career_alignment({
        "technical": 80,
        "professional": None,
        "interests": 80,
        "preferences": None
    })

    assert result == 80


def test_insufficient_dimensions():

    assert calculate_career_alignment({
        "technical": 80
    }) is None


def test_career_classification():

    assert classify_career_alignment(90) == (
        "Strong alignment"
    )


def test_prepare_profile():

    profile = prepare_career_profile(
        {
            "success": True,
            "technical_skills": ["Python"],
            "soft_skills": ["Communication"]
        },
        ["Artificial Intelligence"],
        ["Building Products"]
    )

    assert "Python" in profile["technical_skills"]


def test_invalid_resume_analysis():

    with pytest.raises(ValueError):

        prepare_career_profile(
            {"success": False},
            [],
            []
        )


def test_invalid_interest():

    with pytest.raises(ValueError):

        prepare_career_profile(
            {"success": True},
            ["Unsupported interest"],
            ["Building Products"]
        )


def test_evaluate_role():

    role = load_career_roles()[0]

    result = evaluate_career_role(
        create_profile(),
        role
    )

    assert result["role_id"] == role["id"]

    assert result["score"] is not None

    assert 0 <= result["score"] <= 100


def test_career_prediction():

    result = predict_career_paths(
        create_profile(),
        limit=5
    )

    assert result["success"]

    assert len(result["recommendations"]) == 5


def test_career_ranking():

    result = predict_career_paths(
        create_profile()
    )

    scores = [
        item["score"]
        for item in result["recommendations"]
    ]

    assert scores == sorted(
        scores,
        reverse=True
    )


def test_invalid_career_profile():

    result = predict_career_paths({})

    assert not result["success"]


def test_invalid_recommendation_limit():

    result = predict_career_paths(
        create_profile(),
        limit=100
    )

    assert not result["success"]