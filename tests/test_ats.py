
from services.nlp_service import analyze_resume_text

from services.profile_service import (
    build_professional_profile
)

from services.ats_service import (
    analyze_ats,
    classify_score,
    evaluate_contacts,
    evaluate_background,
    evaluate_content,
    find_action_verbs,
    find_quantified_achievements,
    CATEGORY_WEIGHTS
)


# Create sample professional analysis
def create_sample_analysis():

    text = """
    Example Person
    Software Developer
    person@example.com
    +91 9876543210

    SUMMARY
    Software developer interested in building
    reliable web applications.

    SKILLS
    Python, JavaScript, React.js, MySQL, Git

    EDUCATION
    Bachelor of Engineering
    Information Technology
    2022 - 2026

    PROJECTS
    Example App — Web Application
    Developed a web application using Python.
    Implemented REST APIs and integrated MySQL.
    Created 20 test cases.
    Improved processing time by 25%.
    """

    analysis = analyze_resume_text(text)

    analysis["professional_profile"] = (
        build_professional_profile(
            analysis
        )
    )

    return analysis


# Test score weights
def test_category_weights():

    assert sum(
        CATEGORY_WEIGHTS.values()
    ) == 100


# Test complete analysis
def test_complete_ats_analysis():

    result = analyze_ats(
        create_sample_analysis()
    )

    assert result["success"]

    assert 0 <= result["score"] <= 100

    assert len(result["categories"]) == 6

    assert result["total_checks"] == 20


# Test score calculation
def test_score_calculation():

    result = analyze_ats(
        create_sample_analysis()
    )

    assert result["score"] == sum(
        category["score"]
        for category in result["categories"]
    )


# Test category limits
def test_category_limits():

    result = analyze_ats(
        create_sample_analysis()
    )

    for category in result["categories"]:

        assert (
            0
            <= category["score"]
            <= category["max_score"]
        )

        assert category["max_score"] == sum(

            check["max_score"]

            for check in category["checks"]
        )


# Test complete contact details
def test_contact_information():

    result = evaluate_contacts({
        "contacts": {
            "emails": ["person@example.com"],
            "phone_numbers": ["+91 9876543210"]
        }
    })

    assert result["score"] == 10


# Test missing contact information
def test_missing_contacts():

    result = evaluate_contacts({
        "contacts": {
            "emails": [],
            "phone_numbers": []
        }
    })

    assert result["score"] == 0


# Test action verb recognition
def test_action_verbs():

    result = find_action_verbs(
        "Developed, designed and implemented applications."
    )

    assert "developed" in result

    assert "designed" in result

    assert "implemented" in result


# Test achievement pattern recognition
def test_quantified_achievements():

    result = find_quantified_achievements(
        "Improved speed by 25% "
        "and created 20 test cases."
    )

    assert "25%" in result

    assert "20 test cases" in result


# Test that years are not achievements
def test_year_is_not_achievement():

    result = find_quantified_achievements(
        "Bachelor of Engineering 2022 - 2026"
    )

    assert result == []


# Test repeated content detection
def test_repeated_content():

    result = evaluate_content({
        "cleaned_text": (
            "Developed a web application using Python.\n"
            "Developed a web application using Python."
        ),
        "sections": {}
    })

    assert (
        result["details"]["repeated_lines"] == 1
    )


# Test fresher with academic projects
def test_fresher_background():

    profile = {
        "education": [
            {
                "years_mentioned": [
                    "2022",
                    "2026"
                ]
            }
        ],
        "experience": [],
        "projects": [
            {
                "possible_title": "Example App"
            }
        ]
    }

    result = evaluate_background(profile)

    assert result["score"] == 20


# Test score classification
def test_score_classification():

    assert classify_score(95) == (
        "Excellent foundation"
    )

    assert classify_score(82) == (
        "Strong foundation"
    )

    assert classify_score(65) == (
        "Room for improvement"
    )

    assert classify_score(45) == (
        "Needs improvement"
    )


# Test recommendation consistency
def test_recommendations():

    result = analyze_ats(
        create_sample_analysis()
    )

    assert (

        result["passed_checks"]

        + result["improvement_count"]

        == result["total_checks"]
    )

    assert sum(

        item["points_available"]

        for item in result["recommendations"]

    ) == 100 - result["score"]


# Test missing professional profile
def test_missing_profile():

    result = analyze_ats({
        "success": True,
        "cleaned_text": "Example resume"
    })

    assert not result["success"]


# Test invalid analysis
def test_invalid_analysis():

    result = analyze_ats(None)

    assert not result["success"]
