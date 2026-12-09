
import re

from collections import Counter


# ATS scoring configuration
ATS_VERSION = "1.0"

CATEGORY_WEIGHTS = {
    "Contact information": 10,
    "Resume structure": 20,
    "Skill presentation": 20,
    "Content quality": 20,
    "Professional background": 20,
    "Readability": 10
}


# Common resume action verbs
ACTION_VERBS = {
    "developed",
    "designed",
    "implemented",
    "created",
    "built",
    "managed",
    "optimized",
    "improved",
    "automated",
    "tested",
    "deployed",
    "integrated",
    "configured",
    "analyzed",
    "resolved",
    "maintained",
    "collaborated",
    "delivered",
    "reduced",
    "increased",
    "led",
    "achieved",
    "completed",
    "contributed",
    "engineered",
    "supported",
    "debugged",
    "documented",
    "enhanced",
    "established"
}


# Create an individual ATS check
def create_check(
    name,
    passed,
    points,
    recommendation,
    priority="medium"
):

    return {
        "name": name,
        "status": "passed" if passed else "needs_improvement",
        "score": points if passed else 0,
        "max_score": points,
        "recommendation": recommendation,
        "priority": priority
    }


# Create a scoring category
def create_category(name, checks):

    return {
        "name": name,
        "score": sum(
            check["score"]
            for check in checks
        ),
        "max_score": CATEGORY_WEIGHTS[name],
        "checks": checks
    }


# Evaluate contact information
def evaluate_contacts(analysis):

    contacts = analysis.get("contacts", {})

    checks = [

        create_check(
            "Email address detected",
            bool(contacts.get("emails")),
            5,
            "Include a professional email address.",
            "high"
        ),

        create_check(
            "Phone number detected",
            bool(contacts.get("phone_numbers")),
            5,
            "Include a reachable phone number.",
            "high"
        )
    ]

    return create_category(
        "Contact information",
        checks
    )


# Evaluate resume structure
def evaluate_structure(analysis, profile):

    sections = analysis.get("sections", {})

    checks = [

        create_check(
            "Candidate name detected",
            bool(profile.get("name")),
            4,
            "Place your full name clearly at the top.",
            "high"
        ),

        create_check(
            "Professional summary detected",
            bool(sections.get("summary")),
            4,
            "Consider adding a concise professional summary."
        ),

        create_check(
            "Skills section detected",
            bool(sections.get("skills")),
            4,
            "Use a clear Skills or Technical Skills heading."
        ),

        create_check(
            "Education section detected",
            bool(sections.get("education")),
            4,
            "Use a dedicated Education section."
        ),

        create_check(
            "Experience or projects detected",
            bool(
                sections.get("experience")
                or sections.get("projects")
            ),
            4,
            "Include relevant work, internships or projects.",
            "high"
        )
    ]

    return create_category(
        "Resume structure",
        checks
    )


# Evaluate skill presentation
def evaluate_skills(analysis):

    skills = analysis.get(
        "technical_skills",
        []
    )

    categories = analysis.get(
        "categorized_skills",
        {}
    )

    technical_categories = [

        name for name, values in categories.items()

        if name != "Soft Skills"
        and values
    ]

    sections = analysis.get("sections", {})

    checks = [

        create_check(
            "Recognized technical skills",
            len(skills) > 0,
            10,
            "Include relevant technical skills that you possess."
        ),

        create_check(
            "Multiple technical skill categories",
            len(technical_categories) >= 2,
            5,
            "Organize relevant skills into suitable categories.",
            "low"
        ),

        create_check(
            "Dedicated skills section",
            bool(sections.get("skills")),
            5,
            "Present your skills under a recognizable heading."
        )
    ]

    return create_category(
        "Skill presentation",
        checks
    )


# Identify action verbs
def find_action_verbs(text):

    words = set(
        re.findall(
            r"\b[a-zA-Z]+\b",
            text.lower()
        )
    )

    return sorted(
        words.intersection(ACTION_VERBS)
    )


# Identify possible measurable achievements
def find_quantified_achievements(text):

    pattern = (
        r"\b\d+(?:\.\d+)?\s*%"
        r"|\b\d[\d,]*(?:\.\d+)?\s*"
        r"(?:users|clients|customers|requests|"
        r"hours|minutes|seconds|projects|"
        r"records|transactions|test cases|"
        r"applications|downloads)\b"
    )

    return re.findall(
        pattern,
        text,
        flags=re.IGNORECASE
    )


# Evaluate resume content
def evaluate_content(analysis):

    sections = analysis.get("sections", {})

    text = analysis.get(
        "cleaned_text",
        ""
    )

    descriptive_text = "\n".join([

        sections.get("summary", ""),

        sections.get("experience", ""),

        sections.get("projects", "")
    ])

    achievements_text = "\n".join([

        sections.get("experience", ""),

        sections.get("projects", ""),

        sections.get("achievements", "")
    ])

    action_verbs = find_action_verbs(
        descriptive_text
    )

    quantified = find_quantified_achievements(
        achievements_text
    )

    lines = [

        line.strip().lower()

        for line in text.splitlines()

        if len(line.split()) >= 5
    ]

    frequencies = Counter(lines)

    repeated = sum(

        count - 1

        for count in frequencies.values()

        if count > 1
    )

    repeated_ratio = (
        repeated / len(lines)
        if lines else 0
    )

    checks = [

        create_check(
            "Descriptive professional content",
            len(descriptive_text.split()) >= 50,
            5,
            "Explain your responsibilities and project contributions."
        ),

        create_check(
            "Action verbs detected",
            len(action_verbs) >= 3,
            5,
            "Use action verbs such as developed, built and implemented."
        ),

        create_check(
            "Quantified achievements detected",
            bool(quantified),
            5,
            "Include measurable outcomes where accurate and applicable."
        ),

        create_check(
            "Limited repeated content",
            bool(lines) and repeated_ratio <= 0.10,
            5,
            "Review repeated content and unnecessary duplicate sentences.",
            "low"
        )
    ]

    category = create_category(
        "Content quality",
        checks
    )

    category["details"] = {
        "action_verbs": action_verbs,
        "quantified_achievements": quantified,
        "repeated_lines": repeated
    }

    return category


# Evaluate professional background
def evaluate_background(profile):

    education = profile.get(
        "education",
        []
    )

    experience = profile.get(
        "experience",
        []
    )

    projects = profile.get(
        "projects",
        []
    )

    has_dates = any(

        record.get("years_mentioned")

        for record in education + experience
    )

    checks = [

        create_check(
            "Education information available",
            bool(education),
            8,
            "Include your academic qualifications and institution."
        ),

        create_check(
            "Experience or project information available",
            bool(experience or projects),
            8,
            "Describe relevant employment, internships or academic projects.",
            "high"
        ),

        create_check(
            "Academic or employment years detected",
            has_dates,
            4,
            "Include accurate education or employment dates."
        )
    ]

    return create_category(
        "Professional background",
        checks
    )


# Evaluate basic text readability
def evaluate_readability(analysis):

    text = analysis.get(
        "cleaned_text",
        ""
    )

    word_count = len(text.split())

    unusual_characters = sum(

        char == "\ufffd"

        or (
            not char.isprintable()
            and char not in "\n\t\r"
        )

        for char in text
    )

    unusual_ratio = (
        unusual_characters / len(text)
        if text else 1
    )

    lines = [

        line.strip()

        for line in text.splitlines()

        if line.strip()
    ]

    long_lines = sum(

        len(line.split()) > 60

        for line in lines
    )

    long_line_ratio = (
        long_lines / len(lines)
        if lines else 1
    )

    checks = [

        create_check(
            "Sufficient readable text",
            word_count >= 100,
            4,
            "Check that the document contains sufficient readable text.",
            "high"
        ),

        create_check(
            "Limited corrupted characters",
            unusual_ratio <= 0.01,
            3,
            "Review text extraction for broken or unreadable characters."
        ),

        create_check(
            "Manageable extracted line lengths",
            long_line_ratio <= 0.10,
            3,
            "Consider clearer sections and concise bullet points.",
            "low"
        )
    ]

    category = create_category(
        "Readability",
        checks
    )

    category["details"] = {
        "word_count": word_count,
        "unusual_characters": unusual_characters,
        "long_lines": long_lines
    }

    return category


# Classify the overall score
def classify_score(score):

    if score >= 90:
        return "Excellent foundation"

    if score >= 80:
        return "Strong foundation"

    if score >= 60:
        return "Room for improvement"

    if score >= 40:
        return "Needs improvement"

    return "Significant improvements recommended"


# Generate ATS analysis
def analyze_ats(analysis):

    if not analysis or not analysis.get("success"):

        return {
            "success": False,
            "message": "A completed resume analysis is required."
        }

    if not analysis.get("cleaned_text", "").strip():

        return {
            "success": False,
            "message": "Readable resume content is required."
        }

    profile = analysis.get(
        "professional_profile"
    )

    if not profile:

        return {
            "success": False,
            "message": "Professional profile is required."
        }

    categories = [

        evaluate_contacts(analysis),

        evaluate_structure(
            analysis,
            profile
        ),

        evaluate_skills(analysis),

        evaluate_content(analysis),

        evaluate_background(profile),

        evaluate_readability(analysis)
    ]

    total_score = sum(

        category["score"]

        for category in categories
    )

    all_checks = [

        check

        for category in categories

        for check in category["checks"]
    ]

    passed_checks = [

        check

        for check in all_checks

        if check["status"] == "passed"
    ]

    recommendations = [

        {
            "category": category["name"],
            "issue": check["name"],
            "message": check["recommendation"],
            "priority": check["priority"],
            "points_available": (
                check["max_score"] - check["score"]
            )
        }

        for category in categories

        for check in category["checks"]

        if check["status"] != "passed"
    ]

    priority_order = {
        "high": 0,
        "medium": 1,
        "low": 2
    }

    recommendations.sort(

        key=lambda item: (

            priority_order[item["priority"]],

            -item["points_available"]
        )
    )

    return {
        "success": True,
        "version": ATS_VERSION,
        "score": total_score,
        "max_score": 100,
        "rating": classify_score(total_score),
        "categories": categories,
        "total_checks": len(all_checks),
        "passed_checks": len(passed_checks),
        "improvement_count": len(recommendations),
        "priority_issues": sum(
            item["priority"] == "high"
            for item in recommendations
        ),
        "recommendations": recommendations,
        "disclaimer": (
            "This is ResuCore's heuristic resume score, "
            "not an official ATS result or hiring prediction."
        )
    }
