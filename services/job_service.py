
import re

from services.nlp_service import extract_skills
from utils.text_processor import clean_text


MIN_DESCRIPTION_LENGTH = 50

MAX_DESCRIPTION_LENGTH = 30000


# Validate job information
def validate_job_details(title, company, description):

    title = title.strip()
    company = company.strip()
    description = description.strip()

    if not title:
        return False, "Please enter the job title."

    if len(title) > 150:
        return False, "Job title is too long."

    if len(company) > 150:
        return False, "Company name is too long."

    if len(description) < MIN_DESCRIPTION_LENGTH:
        return False, (
            "Job description must contain at least "
            "50 characters."
        )

    if len(description) > MAX_DESCRIPTION_LENGTH:
        return False, (
            "Job description must not exceed "
            "30,000 characters."
        )

    return True, "Job details are valid."


# Identify mentioned experience requirements
def extract_experience_requirements(text):

    pattern = (
        r"\b\d{1,2}"
        r"(?:\s*[-–]\s*\d{1,2})?"
        r"\s*\+?\s*"
        r"years?(?:\s+of)?"
        r"(?:\s+professional)?"
        r"\s+experience\b"
    )

    matches = re.findall(
        pattern,
        text,
        flags=re.IGNORECASE
    )

    return list(dict.fromkeys(matches))


# Extract possible qualification requirements
def extract_qualification_mentions(text):

    pattern = (
        r"\b(?:bachelor(?:'s)?|"
        r"master(?:'s)?|"
        r"diploma|"
        r"graduate|"
        r"b\.?tech|"
        r"m\.?tech|"
        r"b\.e\.?|"
        r"mca|bca|mba)\b"
    )

    matches = re.findall(
        pattern,
        text,
        flags=re.IGNORECASE
    )

    return sorted({
        match.lower()
        for match in matches
    })


# Process job description
def analyze_job_description(title, company, description):

    valid, message = validate_job_details(
        title,
        company,
        description
    )

    if not valid:

        return {
            "success": False,
            "message": message
        }

    cleaned_text = clean_text(description)

    categorized_skills = extract_skills(
        cleaned_text
    )

    all_skills = sorted({

        skill

        for skills in categorized_skills.values()

        for skill in skills
    })

    soft_skills = categorized_skills.get(
        "Soft Skills",
        []
    )

    technical_skills = [

        skill for skill in all_skills

        if skill not in soft_skills
    ]

    return {
        "success": True,
        "message": "Job description processed.",
        "job_title": title.strip(),
        "company": company.strip() or "Not specified",
        "cleaned_text": cleaned_text,
        "word_count": len(cleaned_text.split()),
        "character_count": len(cleaned_text),
        "skills": all_skills,
        "technical_skills": technical_skills,
        "soft_skills": soft_skills,
        "categorized_skills": categorized_skills,
        "total_skills": len(all_skills),
        "experience_mentions": (
            extract_experience_requirements(cleaned_text)
        ),
        "qualification_mentions": (
            extract_qualification_mentions(cleaned_text)
        )
    }
