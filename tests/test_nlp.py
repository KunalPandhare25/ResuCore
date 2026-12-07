from utils.text_processor import (
    clean_text,
    extract_emails,
    extract_phone_numbers,
    extract_links,
    detect_sections
)

from services.nlp_service import (
    extract_skills,
    analyze_resume_text
)


# Test text normalization
def test_clean_text():

    result = clean_text(
        "Python    JavaScript\n\n\nReact"
    )

    assert result == "Python JavaScript\n\nReact"


# Test email extraction
def test_email_extraction():

    result = extract_emails(
        "Contact: developer@example.com"
    )

    assert "developer@example.com" in result


# Test phone extraction
def test_phone_extraction():

    result = extract_phone_numbers(
        "Phone: +91 9876543210"
    )

    assert "+91 9876543210" in result


# Test professional link extraction
def test_link_extraction():

    result = extract_links(
        "github.com/example"
    )

    assert "https://github.com/example" in result


# Test section detection
def test_section_detection():

    text = """
    SUMMARY
    Software developer

    TECHNICAL SKILLS
    Python, React

    EDUCATION
    Bachelor of Engineering
    """

    sections = detect_sections(text)

    assert "summary" in sections
    assert "skills" in sections
    assert "education" in sections


# Test programming language extraction
def test_programming_skills():

    skills = extract_skills(
        "Python and JavaScript"
    )

    assert "Python" in skills[
        "Programming Languages"
    ]

    assert "JavaScript" in skills[
        "Programming Languages"
    ]


# Test Java and JavaScript separation
def test_skill_boundaries():

    skills = extract_skills(
        "JavaScript developer"
    )

    languages = skills.get(
        "Programming Languages",
        []
    )

    assert "JavaScript" in languages

    assert "Java" not in languages


# Test skill aliases
def test_skill_aliases():

    skills = extract_skills(
        "ReactJS, React.js and React"
    )

    frontend = skills.get(
        "Frontend Development",
        []
    )

    assert frontend.count("React.js") == 1


# Test case insensitive matching
def test_case_insensitive():

    skills = extract_skills(
        "PYTHON, python, Python"
    )

    languages = skills.get(
        "Programming Languages",
        []
    )

    assert languages.count("Python") == 1


# Test technical symbols
def test_special_character_skills():

    skills = extract_skills(
        "C++ and C#"
    )

    languages = skills.get(
        "Programming Languages",
        []
    )

    assert "C++" in languages

    assert "C#" in languages


# Test overlapping skills
def test_overlapping_skills():

    skills = extract_skills(
        "Generative AI"
    )

    ai_skills = skills.get(
        "AI and Machine Learning",
        []
    )

    assert "Generative AI" in ai_skills

    assert "Artificial Intelligence" not in ai_skills


# Test soft skill extraction
def test_soft_skills():

    skills = extract_skills(
        "Communication and problem-solving"
    )

    assert "Communication" in skills[
        "Soft Skills"
    ]

    assert "Problem Solving" in skills[
        "Soft Skills"
    ]


# Test complete NLP analysis
def test_complete_analysis():

    text = """
    Example Developer

    SUMMARY
    Software developer

    TECHNICAL SKILLS
    Python, React.js, MySQL

    SOFT SKILLS
    Teamwork
    """

    result = analyze_resume_text(text)

    assert result["success"]

    assert result["total_skills"] == 4

    assert "Python" in result["skills"]

    assert "Teamwork" in result["soft_skills"]


# Test professional URL handling
def test_url_is_not_skill_evidence():

    result = analyze_resume_text(
        "Profile: https://github.com/example"
    )

    assert "GitHub" not in result["skills"]


# Test empty input
def test_empty_resume():

    result = analyze_resume_text("")

    assert not result["success"]