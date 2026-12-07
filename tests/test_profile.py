
from services.nlp_service import analyze_resume_text

from services.profile_service import (
    extract_candidate_name,
    extract_headline,
    identify_degree,
    identify_disciplines,
    extract_years,
    extract_education,
    extract_experience,
    extract_projects,
    extract_certifications,
    extract_languages,
    build_professional_profile
)


# Test candidate name
def test_candidate_name():

    result = extract_candidate_name(
        "EXAMPLE DEVELOPERSON\n"
        "Software Engineer\n"
        "person@example.com"
    )

    assert result == "Example Developerson"


# Test missing candidate name
def test_missing_name():

    result = extract_candidate_name(
        "RESUME\n"
        "Software Developer\n"
        "person@example.com"
    )

    assert result is None


# Test professional headline
def test_headline():

    result = extract_headline(
        "Example Person\n"
        "Information Technology Graduate",
        "Example Person"
    )

    assert result == "Information Technology Graduate"


# Test degree recognition
def test_degree_identification():

    assert identify_degree(
        "B.E. in Information Technology"
    ) == "Bachelor of Engineering"


# Test academic disciplines
def test_disciplines():

    result = identify_disciplines(
        "Bachelor of Engineering in Information Technology"
    )

    assert "Information Technology" in result


# Test year extraction
def test_year_extraction():

    result = extract_years(
        "2022 - 2026"
    )

    assert result == ["2022", "2026"]


# Test education extraction
def test_education():

    text = (
        "Bachelor of Engineering\n"
        "Information Technology\n"
        "Example College of Engineering\n"
        "2022 - 2026\n"
        "CGPA: 8.2"
    )

    result = extract_education(text)

    assert len(result) == 1

    assert result[0]["degree"] == (
        "Bachelor of Engineering"
    )

    assert "Information Technology" in (
        result[0]["disciplines"]
    )

    assert "2026" in (
        result[0]["years_mentioned"]
    )

    assert result[0]["academic_scores"]


# Test multiple qualifications
def test_multiple_education():

    result = extract_education(
        "Bachelor of Engineering\n"
        "2022 - 2026\n"
        "Higher Secondary\n"
        "2020 - 2022"
    )

    assert len(result) == 2


# Test experience extraction
def test_experience():

    result = extract_experience(
        "Software Developer Intern\n"
        "Example Technologies\n"
        "2025 - 2026\n"
        "Developed Python applications."
    )

    assert len(result) == 1

    assert "2025" in (
        result[0]["years_mentioned"]
    )


# Test ongoing employment
def test_ongoing_experience():

    result = extract_experience(
        "Software Developer\n"
        "2025 - Present"
    )

    assert result[0]["ongoing_mentioned"]


# Test project extraction
def test_projects():

    text = (
        "TicketFlow — Helpdesk System\n"
        "Built with React, Node.js and MongoDB."
    )

    result = extract_projects(text)

    assert result[0]["possible_title"] == (
        "TicketFlow"
    )

    assert "MongoDB" in (
        result[0]["technologies_mentioned"]
    )


# Test certification extraction
def test_certifications():

    result = extract_certifications(
        "Python Fundamentals\n"
        "Web Development Course"
    )

    assert len(result) == 2

    assert "Python Fundamentals" in result


# Test language extraction
def test_languages():

    result = extract_languages(
        "English, Hindi, Marathi"
    )

    assert "English" in result

    assert "Hindi" in result

    assert "Marathi" in result


# Test empty sections
def test_empty_sections():

    assert extract_education("") == []

    assert extract_experience("") == []

    assert extract_projects("") == []

    assert extract_certifications("") == []


# Test complete structured profile
def test_complete_profile():

    text = """
    Example Person
    Software Developer
    person@example.com

    SUMMARY
    Developer interested in software engineering.

    SKILLS
    Python, React.js, MySQL

    EDUCATION
    Bachelor of Engineering
    Information Technology
    2022 - 2026

    PROJECTS
    Example App — Web Application
    Built using Python and React.js.

    CERTIFICATIONS
    Python Fundamentals

    LANGUAGES
    English, Hindi
    """

    analysis = analyze_resume_text(text)

    assert analysis["success"]

    profile = build_professional_profile(
        analysis
    )

    assert profile["name"] == "Example Person"

    assert len(profile["education"]) == 1

    assert "Python" in profile["skills"]

    assert len(profile["projects"]) == 1

    assert "English" in profile["languages"]

    assert profile["coverage"]["percentage"] == 87.5


# Test missing experience
def test_fresher_profile():

    analysis = analyze_resume_text(
        "Example Person\n"
        "SKILLS\n"
        "Python and JavaScript"
    )

    profile = build_professional_profile(
        analysis
    )

    assert profile["experience"] == []

    assert (
        "Experience"
        in profile["coverage"]["not_detected"]
    )
