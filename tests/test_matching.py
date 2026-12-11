
from services.job_service import (
    validate_job_details,
    analyze_job_description,
    extract_experience_requirements,
    extract_qualification_mentions
)

from services.matching_service import (
    compare_skills,
    classify_match,
    match_resume_to_job
)

from services.nlp_service import analyze_resume_text


# Test valid job information
def test_valid_job_details():

    valid, _ = validate_job_details(
        "Python Developer",
        "Example Company",
        "Looking for a developer with Python and "
        "MySQL experience to build web applications."
    )

    assert valid


# Test missing job title
def test_missing_job_title():

    valid, _ = validate_job_details(
        "",
        "Example Company",
        "Looking for a developer with Python and "
        "MySQL experience to build web applications."
    )

    assert not valid


# Test short job description
def test_short_job_description():

    valid, _ = validate_job_details(
        "Developer",
        "Example Company",
        "Python"
    )

    assert not valid


# Test oversized description
def test_oversized_description():

    valid, _ = validate_job_details(
        "Developer",
        "Example Company",
        "Python " * 5000
    )

    assert not valid


# Test job skill extraction
def test_job_skill_extraction():

    result = analyze_job_description(
        "Full Stack Developer",
        "Example Company",
        "Looking for a developer with Python, "
        "ReactJS, MySQL and Docker experience."
    )

    assert result["success"]

    assert "Python" in result["skills"]

    assert "React.js" in result["skills"]

    assert "Docker" in result["skills"]


# Test experience extraction
def test_experience_extraction():

    result = extract_experience_requirements(
        "Candidates need 2-4 years of experience."
    )

    assert "2-4 years of experience" in result


# Test qualification extraction
def test_qualification_extraction():

    result = extract_qualification_mentions(
        "Bachelor's degree or MCA preferred."
    )

    assert "bachelor's" in result

    assert "mca" in result


# Test exact skill match
def test_exact_match():

    result = compare_skills(
        ["Python", "MySQL"],
        ["Python", "MySQL"]
    )

    assert result["percentage"] == 100

    assert result["missing_skills"] == []


# Test partial skill match
def test_partial_match():

    result = compare_skills(
        ["Python", "MySQL"],
        ["Python", "Docker"]
    )

    assert result["percentage"] == 50

    assert result["matched_skills"] == ["Python"]

    assert result["missing_skills"] == ["Docker"]


# Test zero matching skills
def test_zero_match():

    result = compare_skills(
        ["Python"],
        ["Java"]
    )

    assert result["percentage"] == 0

    assert result["matched_count"] == 0


# Test no detected job skills
def test_empty_job_skills():

    result = compare_skills(
        ["Python", "MySQL"],
        []
    )

    assert result["percentage"] is None


# Test duplicate prevention
def test_duplicate_skills():

    result = compare_skills(
        ["Python", "Python"],
        ["Python", "Python", "Docker"]
    )

    assert result["percentage"] == 50

    assert result["matched_count"] == 1

    assert result["job_skill_count"] == 2


# Test additional resume skills
def test_additional_skills():

    result = compare_skills(
        ["Python", "MySQL", "Git"],
        ["Python"]
    )

    assert result["percentage"] == 100

    assert result["additional_skills"] == [
        "Git",
        "MySQL"
    ]


# Test score classification
def test_match_classification():

    assert classify_match(90) == (
        "Strong skill alignment"
    )

    assert classify_match(65) == (
        "Partial skill alignment"
    )

    assert classify_match(None) == (
        "Insufficient skill information"
    )


# Test complete matching workflow
def test_complete_job_match():

    resume = analyze_resume_text(
        "SKILLS\nPython, React.js, MySQL"
    )

    job = analyze_job_description(
        "Developer",
        "Example Company",
        "Seeking a developer with Python, ReactJS, "
        "MySQL and Docker experience."
    )

    result = match_resume_to_job(
               resume,
               job,
               include_semantic=False
                )
    
    assert result["success"]

    assert result["keyword_match"] == 75

    assert result["overall"]["missing_skills"] == [
        "Docker"
    ]

    assert result["recommendations"]


# Test invalid resume analysis
def test_invalid_resume():

    result = match_resume_to_job(
        None,
        {"success": True}
    )

    assert not result["success"]


# Test invalid job analysis
def test_invalid_job():

    result = match_resume_to_job(
        {"success": True},
        {"success": False}
    )

    assert not result["success"]

# Test lexical matching integration
def test_lexical_integration():

    resume = analyze_resume_text(
        "SKILLS\nPython, React.js, MySQL"
    )

    job = analyze_job_description(
        "Developer",
        "Example Company",
        "Seeking a Python and React developer "
        "with MySQL and web development experience."
    )

    result = match_resume_to_job(
        resume,
        job,
        include_semantic=False
    )

    assert result["success"]

    assert result["lexical_similarity"]["success"]

    assert (
        result["lexical_similarity"]["score"] > 0
    )


# Test optional semantic processing
def test_semantic_disabled():

    resume = analyze_resume_text(
        "SKILLS\nPython, React.js, MySQL"
    )

    job = analyze_job_description(
        "Developer",
        "Example Company",
        "Seeking a Python and React developer "
        "with MySQL and web development experience."
    )

    result = match_resume_to_job(
        resume,
        job,
        include_semantic=False
    )

    assert result["success"]

    assert (
        result["semantic_similarity"]["score"]
        is None
    )


# Test semantic failure fallback
def test_semantic_failure_fallback():

    from unittest.mock import patch

    resume = analyze_resume_text(
        "SKILLS\nPython, React.js, MySQL"
    )

    job = analyze_job_description(
        "Developer",
        "Example Company",
        "Seeking a Python and React developer "
        "with MySQL and web development experience."
    )

    with patch(
        "services.matching_service."
        "calculate_semantic_similarity",
        return_value={
            "success": False,
            "score": None,
            "message": "Model unavailable"
        }
    ):

        result = match_resume_to_job(
            resume,
            job
        )

    assert result["success"]

    assert result["lexical_similarity"]["success"]

    assert not result["semantic_similarity"]["success"]
    
    # Test compatibility integration
def test_compatibility_integration():

    resume = analyze_resume_text(
        "SKILLS\nPython, React.js, MySQL"
    )

    job = analyze_job_description(
        "Software Developer",
        "Example Company",
        "Looking for a Python and React developer "
        "with MySQL and web development experience."
    )

    result = match_resume_to_job(
        resume,
        job,
        include_semantic=False
    )

    assert result["success"]
    assert "compatibility" in result
    assert result["compatibility"]["success"]
    assert result["compatibility"]["score"] is not None
    assert result["compatibility"]["evaluation_type"] == "partial"