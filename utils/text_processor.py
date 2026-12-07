import re
import unicodedata


# Resume section aliases
SECTION_ALIASES = {
    "summary": [
        "summary",
        "professional summary",
        "career objective",
        "objective",
        "profile",
        "about me"
    ],
    "skills": [
        "skills",
        "technical skills",
        "key skills",
        "core competencies",
        "programming language",
        "programming languages",
        "tools",
        "tools / platform",
        "tools and technologies",
        "technologies",
        "soft skills"
    ],
    "education": [
        "education",
        "academic background",
        "academic qualifications",
        "qualifications"
    ],
    "experience": [
        "experience",
        "work experience",
        "professional experience",
        "employment history",
        "internship",
        "internships"
    ],
    "projects": [
        "projects",
        "academic projects",
        "personal projects",
        "technical projects"
    ],
    "certifications": [
        "certifications",
        "certificates",
        "courses",
        "training"
    ],
    "achievements": [
        "achievements",
        "awards",
        "honors",
        "accomplishments"
    ],
    "languages": [
        "languages",
        "known languages",
        "language proficiency"
    ],
    "interests": [
        "interests",
        "hobbies"
    ]
}


# Clean extracted resume text
def clean_text(text):

    if not text:
        return ""

    text = unicodedata.normalize("NFKC", text)

    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")
    text = text.replace("\u00a0", " ")
    text = text.replace("\u200b", "")

    text = re.sub(r"[ \t]+", " ", text)

    text = re.sub(r"\n[ \t]+", "\n", text)

    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


# Extract email addresses
def extract_emails(text):

    pattern = (
        r"[A-Za-z0-9._%+-]+"
        r"@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
    )

    emails = re.findall(pattern, text)

    return sorted({
        email.lower() for email in emails
    })


# Extract possible phone numbers
def extract_phone_numbers(text):

    pattern = (
        r"(?<![\w.+-])"
        r"(?:\+91[-.\s]?)?"
        r"[6-9]\d{4}[-.\s]?\d{5}"
        r"(?!\w)"
    )

    matches = re.findall(pattern, text)

    phone_numbers = set()

    for match in matches:

        digits = re.sub(r"\D", "", match)

        if len(digits) == 12 and digits.startswith("91"):
            digits = digits[2:]

        if len(digits) == 10:
            phone_numbers.add("+91 " + digits)

    return sorted(phone_numbers)


# Extract professional links
def extract_links(text):

    pattern = (
        r"(?:https?://|www\.)[^\s<>\"']+"
        r"|(?:linkedin\.com/in/|github\.com/)"
        r"[^\s<>\"']+"
    )

    matches = re.findall(
        pattern,
        text,
        flags=re.IGNORECASE
    )

    links = set()

    for match in matches:

        link = match.rstrip(".,;:)]}")

        if not link.lower().startswith(
            ("http://", "https://")
        ):
            link = "https://" + link

        links.add(link)

    return sorted(links)


# Normalize section headings
def normalize_heading(heading):

    heading = heading.lower().strip()

    heading = heading.strip(" :•-*|")

    heading = re.sub(r"\s+", " ", heading)

    return heading


# Detect resume sections
def detect_sections(text):

    sections = {
        "header": []
    }

    heading_map = {
        normalize_heading(alias): section

        for section, aliases
        in SECTION_ALIASES.items()

        for alias in aliases
    }

    current_section = "header"

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        normalized = normalize_heading(line)

        if normalized in heading_map:

            current_section = heading_map[normalized]

            sections.setdefault(
                current_section,
                []
            )

        else:

            sections.setdefault(
                current_section,
                []
            ).append(line)

    return {
        section: "\n".join(lines)

        for section, lines in sections.items()

        if lines
    }


# Extract contact information
def extract_contact_information(text):

    links = extract_links(text)

    return {
        "emails": extract_emails(text),
        "phone_numbers": extract_phone_numbers(text),
        "linkedin": [
            link for link in links
            if "linkedin.com/in/" in link.lower()
        ],
        "github": [
            link for link in links
            if "github.com/" in link.lower()
        ],
        "links": links
    }