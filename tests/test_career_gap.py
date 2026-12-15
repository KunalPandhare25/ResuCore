
from services.career_gap_service import (
    normalize_skills,
    calculate_skill_coverage,
    classify_skill_coverage,
    build_learning_priorities,
    analyze_career_gaps
)


# Create sample job comparison
def create_sample_match():

    return {
        "success": True,
        "job_title": "Python Developer",
        "company": "Example Company",
        "overall": {
            "matched_skills": [
                "Python",
                "MySQL"
            ],
            "missing_skills": [
                "Docker",
                "FastAPI",
                "Communication"
            ]
        },
        "technical": {
            "missing_skills": [
                "Docker",
                "FastAPI"
            ]
        },
        "soft": {
            "missing_skills": [
                "Communication"
            ]
        }
    }


def test_normalize_skills():

    assert normalize_skills([
        "Python",
        "Python",
        "",
        None,
        " MySQL "
    ]) == ["MySQL", "Python"]


def test_invalid_skill_collection():

    assert normalize_skills("Python") == []


def test_skill_coverage():

    result = calculate_skill_coverage(
        ["Python", "MySQL"],
        ["Docker", "AWS"]
    )

    assert result["coverage"] == 50

    assert result["gap_percentage"] == 50


def test_complete_coverage():

    result = calculate_skill_coverage(
        ["Python", "MySQL"],
        []
    )

    assert result["coverage"] == 100


def test_zero_coverage():

    result = calculate_skill_coverage(
        [],
        ["Python"]
    )

    assert result["coverage"] == 0


def test_empty_coverage():

    result = calculate_skill_coverage(
        [],
        []
    )

    assert result["coverage"] is None


def test_coverage_classification():

    assert classify_skill_coverage(90) == (
        "Strong recognized alignment"
    )


def test_insufficient_coverage():

    assert classify_skill_coverage(None) == (
        "Insufficient skill information"
    )


def test_learning_priorities():

    result = build_learning_priorities(
        ["Docker"],
        ["Communication"]
    )

    assert result[0]["priority"] == "High"

    assert result[1]["priority"] == "Medium"


def test_duplicate_priority():

    result = build_learning_priorities(
        ["Python"],
        ["Python"]
    )

    assert len(result) == 1


def test_complete_gap_analysis():

    result = analyze_career_gaps(
        create_sample_match()
    )

    assert result["success"]

    assert result["metrics"]["coverage"] == 40

    assert len(result["technical_gaps"]) == 2

    assert len(result["professional_gaps"]) == 1

    assert len(result["priorities"]) == 3


def test_invalid_match():

    result = analyze_career_gaps(None)

    assert not result["success"]


def test_unsuccessful_match():

    result = analyze_career_gaps({
        "success": False
    })

    assert not result["success"]


def test_unclassified_gap():

    match = create_sample_match()

    match["overall"]["missing_skills"].append(
        "Additional skill"
    )

    result = analyze_career_gaps(match)

    assert "Additional skill" in result["other_gaps"]


def test_matched_skill_not_reported_as_gap():

    match = create_sample_match()

    match["overall"]["missing_skills"].append(
        "Python"
    )

    result = analyze_career_gaps(match)

    assert "Python" not in result["missing_skills"]
