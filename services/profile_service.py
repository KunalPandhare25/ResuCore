
import re

from services.nlp_service import extract_skills
from utils.text_processor import clean_text


# Recognized academic qualifications
DEGREE_PATTERNS = {
    "Bachelor of Engineering": (
        r"\bbachelor of engineering\b"
        r"|\bb\.?\s*e\.?(?!\w)"
    ),
    "Bachelor of Technology": (
        r"\bbachelor of technology\b"
        r"|\bb\.?\s*tech\.?(?!\w)"
    ),
    "Master of Technology": (
        r"\bmaster of technology\b"
        r"|\bm\.?\s*tech\.?(?!\w)"
    ),
    "Master of Engineering": (
        r"\bmaster of engineering\b"
        r"|\bm\.?\s*e\.?(?!\w)"
    ),
    "Bachelor of Computer Applications": (
        r"\bbachelor of computer applications\b"
        r"|\bbca\b"
    ),
    "Master of Computer Applications": (
        r"\bmaster of computer applications\b"
        r"|\bmca\b"
    ),
    "Bachelor of Science": (
        r"\bbachelor of science\b"
        r"|\bb\.?\s*sc\.?(?!\w)"
    ),
    "Master of Science": (
        r"\bmaster of science\b"
        r"|\bm\.?\s*sc\.?(?!\w)"
    ),
    "Bachelor of Commerce": (
        r"\bbachelor of commerce\b"
        r"|\bb\.?\s*com\.?(?!\w)"
    ),
    "Bachelor of Business Administration": (
        r"\bbachelor of business administration\b"
        r"|\bbba\b"
    ),
    "Master of Business Administration": (
        r"\bmaster of business administration\b"
        r"|\bmba\b"
    ),
    "Diploma": r"\bdiploma\b",
    "Higher Secondary": (
        r"\bhigher secondary\b|\bhssc\b|\bhsc\b"
        r"|\bclass 12\b|\b12th\b"
    ),
    "Secondary Education": (
        r"\bsecondary school\b|\bssc\b"
        r"|\bclass 10\b|\b10th\b"
    ),
    "Doctor of Philosophy": (
        r"\bdoctor of philosophy\b|\bph\.?d\.?"
    )
}


# Recognized academic disciplines
DISCIPLINES = [
    "Information Technology",
    "Computer Science and Engineering",
    "Computer Science",
    "Electronics and Communication",
    "Electrical Engineering",
    "Mechanical Engineering",
    "Civil Engineering",
    "Artificial Intelligence",
    "Data Science",
    "Computer Applications",
    "Business Administration"
]


# Common languages
KNOWN_LANGUAGES = [
    "English",
    "Hindi",
    "Marathi",
    "Konkani",
    "Gujarati",
    "Kannada",
    "Tamil",
    "Telugu",
    "Malayalam",
    "Bengali",
    "Punjabi",
    "French",
    "German",
    "Spanish",
    "Japanese",
    "Mandarin",
    "Arabic"
]


# Convert section into non-empty lines
def get_lines(text):

    return [
        line.strip()
        for line in clean_text(text).splitlines()
        if line.strip()
    ]


# Remove common list markers
def remove_list_marker(text):

    return re.sub(
        r"^\s*(?:[•●▪◦*-]|\d+[.)])\s*",
        "",
        text
    ).strip()


# Identify possible candidate name
def extract_candidate_name(header):

    excluded_words = {
        "resume",
        "curriculum",
        "vitae",
        "developer",
        "engineer",
        "engineering",
        "graduate",
        "student",
        "technology",
        "software",
        "professional",
        "portfolio",
        "contact",
        "profile",
        "summary",
        "address",
        "manager",
        "analyst",
        "intern",
        "designer",
        "linkedin",
        "github"
    }

    for line in get_lines(header)[:8]:

        candidate = line.strip()

        if candidate.lower().startswith("name:"):
            candidate = candidate.split(":", 1)[1].strip()

        words = candidate.split()

        if not 2 <= len(words) <= 5:
            continue

        if len(candidate) > 65:
            continue

        if any(char.isdigit() for char in candidate):
            continue

        if any(char in candidate for char in "@:/|,"):
            continue

        if any(
            word.lower().strip(".") in excluded_words
            for word in words
        ):
            continue

        valid_words = all(
            all(
                char.isalpha() or char in ".-'"
                for char in word
            )
            for word in words
        )

        if valid_words:
            return candidate.title()

    return None


# Identify possible professional headline
def extract_headline(header, candidate_name):

    role_pattern = (
        r"\b(developer|engineer|graduate|analyst|"
        r"designer|student|intern|manager|consultant|"
        r"specialist|administrator|tester)\b"
    )

    for line in get_lines(header)[:8]:

        if candidate_name and (
            line.lower() == candidate_name.lower()
        ):
            continue

        if len(line) > 120:
            continue

        if any(char in line for char in "@:/|"):
            continue

        if re.search(
            role_pattern,
            line,
            flags=re.IGNORECASE
        ):
            return line

    return None


# Identify degree
def identify_degree(text):

    for degree, pattern in DEGREE_PATTERNS.items():

        if re.search(
            pattern,
            text,
            flags=re.IGNORECASE
        ):
            return degree

    return None


# Identify academic disciplines
def identify_disciplines(text):

    matches = []

    for discipline in sorted(
        DISCIPLINES,
        key=len,
        reverse=True
    ):

        if re.search(
            rf"\b{re.escape(discipline)}\b",
            text,
            flags=re.IGNORECASE
        ):

            if not any(
                discipline.lower() in match.lower()
                for match in matches
            ):
                matches.append(discipline)

    return matches


# Identify years mentioned in text
def extract_years(text):

    return sorted(set(
        re.findall(
            r"\b(?:19\d{2}|20\d{2})\b",
            text
        )
    ))


# Identify possible institution lines
def extract_institutions(text):

    institutions = []

    pattern = (
        r"\b(university|college|institute|"
        r"school|polytechnic|academy)\b"
    )

    for line in get_lines(text):

        if re.search(
            pattern,
            line,
            flags=re.IGNORECASE
        ):
            institutions.append(
                remove_list_marker(line)
            )

    return list(dict.fromkeys(institutions))


# Identify academic scores
def extract_academic_scores(text):

    pattern = (
        r"\b(?:CGPA|GPA|SGPA|percentage)"
        r"\s*[:=-]?\s*\d+(?:\.\d+)?"
        r"(?:\s*/\s*\d+(?:\.\d+)?)?"
        r"\s*%?"
        r"|\b\d{1,3}(?:\.\d+)?\s*%"
    )

    return [
        match.strip()
        for match in re.findall(
            pattern,
            text,
            flags=re.IGNORECASE
        )
    ]


# Group education around recognized degree lines
def extract_education(section):

    records = []
    current = None
    pending_lines = []

    for line in get_lines(section):

        degree = identify_degree(line)

        if degree:

            if current:
                records.append(current)

            current = {
                "degree": degree,
                "lines": pending_lines + [line]
            }

            pending_lines = []

        elif current:

            current["lines"].append(line)

        else:

            pending_lines.append(line)

    if current:
        records.append(current)

    if not records and pending_lines:

        records.append({
            "degree": None,
            "lines": pending_lines
        })

    education = []

    for record in records:

        content = "\n".join(record["lines"])

        education.append({
            "degree": record["degree"],
            "disciplines": identify_disciplines(content),
            "possible_institutions": extract_institutions(
                content
            ),
            "years_mentioned": extract_years(content),
            "academic_scores": extract_academic_scores(
                content
            ),
            "source_text": content
        })

    return education


# Recognize potential experience headings
def is_experience_heading(line):

    if len(line) > 130:
        return False

    if re.match(r"^[•●▪◦-]", line):
        return False

    pattern = (
        r"\b(intern|developer|engineer|analyst|"
        r"designer|manager|consultant|trainee|"
        r"assistant|executive|tester|specialist)\b"
    )

    return bool(re.search(
        pattern,
        line,
        flags=re.IGNORECASE
    ))


# Group work experience
def extract_experience(section):

    records = []
    current = None

    for line in get_lines(section):

        if is_experience_heading(line):

            if current:
                records.append(current)

            current = {
                "possible_heading": line,
                "lines": [line]
            }

        elif current:

            current["lines"].append(line)

        else:

            current = {
                "possible_heading": None,
                "lines": [line]
            }

    if current:
        records.append(current)

    experience = []

    for record in records:

        content = "\n".join(record["lines"])

        experience.append({
            "possible_heading": record["possible_heading"],
            "years_mentioned": extract_years(content),
            "ongoing_mentioned": bool(
                re.search(
                    r"\b(present|currently|ongoing)\b",
                    content,
                    flags=re.IGNORECASE
                )
            ),
            "source_text": content
        })

    return experience


# Recognize explicit project title patterns
def identify_project_title(line):

    line = remove_list_marker(line)

    pattern = (
        r"^(?:project\s*(?:\d+)?\s*[:.-]\s*)"
        r"(.+)$"
    )

    match = re.match(
        pattern,
        line,
        flags=re.IGNORECASE
    )

    if match:
        return match.group(1).strip()

    parts = re.split(
        r"\s+[—–-]\s+",
        line,
        maxsplit=1
    )

    if len(parts) == 2 and len(parts[0]) <= 65:
        return parts[0].strip()

    return None


# Extract project information
def extract_projects(section):

    records = []
    current = None

    for line in get_lines(section):

        title = identify_project_title(line)

        if title:

            if current:
                records.append(current)

            current = {
                "possible_title": title,
                "lines": [line]
            }

        elif current:

            current["lines"].append(line)

        else:

            current = {
                "possible_title": None,
                "lines": [line]
            }

    if current:
        records.append(current)

    projects = []

    for record in records:

        content = "\n".join(record["lines"])

        matched_skills = extract_skills(content)

        technologies = sorted({
            skill
            for category, skills in matched_skills.items()
            if category != "Soft Skills"
            for skill in skills
        })

        projects.append({
            "possible_title": record["possible_title"],
            "technologies_mentioned": technologies,
            "source_text": content
        })

    return projects


# Extract certification entries
def extract_certifications(section):

    certifications = []

    for line in get_lines(section):

        name = remove_list_marker(line)

        if name:
            certifications.append(name)

    return list(dict.fromkeys(certifications))


# Extract languages
def extract_languages(section):

    languages = []

    for language in KNOWN_LANGUAGES:

        if re.search(
            rf"\b{re.escape(language)}\b",
            section,
            flags=re.IGNORECASE
        ):
            languages.append(language)

    return languages


# Calculate profile information coverage
def calculate_profile_coverage(profile):

    checks = {
        "Candidate name": bool(profile["name"]),
        "Contact information": bool(
            profile["contacts"]["emails"]
            or profile["contacts"]["phone_numbers"]
        ),
        "Professional summary": bool(profile["summary"]),
        "Education": bool(profile["education"]),
        "Skills": bool(profile["skills"]),
        "Projects": bool(profile["projects"]),
        "Certifications": bool(profile["certifications"]),
        "Experience": bool(profile["experience"])
    }

    detected = sum(checks.values())

    total = len(checks)

    percentage = round(
        detected / total * 100,
        1
    )

    return {
        "percentage": percentage,
        "detected": detected,
        "total": total,
        "checks": checks,
        "not_detected": [
            name
            for name, available in checks.items()
            if not available
        ]
    }


# Build structured professional profile
def build_professional_profile(analysis):

    sections = analysis.get("sections", {})

    header = sections.get("header", "")

    candidate_name = extract_candidate_name(header)

    profile = {
        "name": candidate_name,
        "headline": extract_headline(
            header,
            candidate_name
        ),
        "summary": sections.get("summary", ""),
        "contacts": analysis.get(
            "contacts",
            {
                "emails": [],
                "phone_numbers": [],
                "linkedin": [],
                "github": [],
                "links": []
            }
        ),
        "education": extract_education(
            sections.get("education", "")
        ),
        "experience": extract_experience(
            sections.get("experience", "")
        ),
        "projects": extract_projects(
            sections.get("projects", "")
        ),
        "certifications": extract_certifications(
            sections.get("certifications", "")
        ),
        "languages": extract_languages(
            sections.get("languages", "")
        ),
        "achievements": get_lines(
            sections.get("achievements", "")
        ),
        "interests": get_lines(
            sections.get("interests", "")
        ),
        "skills": analysis.get("skills", []),
        "technical_skills": analysis.get(
            "technical_skills",
            []
        ),
        "soft_skills": analysis.get(
            "soft_skills",
            []
        ),
        "categorized_skills": analysis.get(
            "categorized_skills",
            {}
        )
    }

    profile["coverage"] = calculate_profile_coverage(
        profile
    )

    return profile
