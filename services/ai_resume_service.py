
import re

from utils.ai_prompts import build_ai_prompt

from services.ai_service import (
    generate_ai_content
)

from utils.ai_response_validator import (
    validate_feedback_response,
    validate_summary_response
)


AI_RESUME_VERSION = "1.0"

SUMMARY_STYLES = {
    "Professional",
    "Concise",
    "Fresher-friendly",
    "Technical"
}


# Remove common contact information
def sanitize_professional_text(
    value,
    max_length=1000
):

    if not isinstance(value, str):

        return ""

    value = re.sub(
        r"\b[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}\b",
        "[email removed]",
        value
    )

    value = re.sub(
        r"(?:https?://|www\.)\S+",
        "[link removed]",
        value,
        flags=re.IGNORECASE
    )

    value = re.sub(
        r"(?<!\w)\+?\d[\d(). -]{7,}\d(?!\w)",
        "[number removed]",
        value
    )

    value = " ".join(value.split())

    return value[:max_length].strip()


# Prepare bounded list of professional facts
def prepare_text_items(
    values,
    max_items=30,
    max_length=150
):

    if not isinstance(values, list):

        return []

    items = []

    for value in values[:max_items]:

        cleaned = sanitize_professional_text(
            value,
            max_length
        )

        if cleaned:

            items.append(cleaned)

    return list(dict.fromkeys(items))


# Prepare resume context for AI
def prepare_resume_context(analysis):

    if not isinstance(analysis, dict):

        raise ValueError(
            "Valid resume analysis required."
        )

    if not analysis.get("success"):

        raise ValueError(
            "Complete resume analysis required."
        )

    profile = analysis.get(
        "professional_profile", {}
    ) or {}

    education = []

    for item in profile.get("education", [])[:5]:

        if not isinstance(item, dict):
            continue

        education.append({
            "degree": sanitize_professional_text(
                item.get("degree", ""),
                150
            ),
            "disciplines": prepare_text_items(
                item.get("disciplines", []),
                max_items=5
            )
        })

    projects = []

    for item in profile.get("projects", [])[:8]:

        if not isinstance(item, dict):
            continue

        projects.append({
            "title": sanitize_professional_text(
                item.get("possible_title", ""),
                150
            ),
            "technologies": prepare_text_items(
                item.get(
                    "technologies_mentioned", []
                ),
                max_items=15
            )
        })

    ats = analysis.get("ats_analysis", {}) or {}

    ats_recommendations = []

    if ats.get("success"):

        for item in ats.get(
            "recommendations", []
        )[:10]:

            if not isinstance(item, dict):
                continue

            message = sanitize_professional_text(
                item.get("message", ""),
                350
            )

            if message:

                ats_recommendations.append({
                    "category": sanitize_professional_text(
                        item.get("category", ""),
                        100
                    ),
                    "recommendation": message
                })

    return {
        "technical_skills": prepare_text_items(
            analysis.get("technical_skills", []),
            max_items=60
        ),
        "soft_skills": prepare_text_items(
            analysis.get("soft_skills", []),
            max_items=20
        ),
        "education": education,
        "projects": projects,
        "detected_sections": prepare_text_items(
            list(
                analysis.get("sections", {}).keys()
            ),
            max_items=20
        ),
        "experience_entries_detected": len(
            profile.get("experience", [])
        ),
        "ats_score": (
            ats.get("score")
            if ats.get("success")
            else None
        ),
        "ats_recommendations": ats_recommendations
    }


# Prepare feedback prompt
def build_feedback_prompt(
    context,
    target_role=""
):

    target_role = sanitize_professional_text(
        target_role,
        150
    )

    payload = {
        "target_role": target_role or "Not specified",
        "resume_facts": context
    }

    return build_ai_prompt(
        "feedback",
        payload
    )


# Prepare professional summary prompt
def build_summary_prompt(
    context,
    target_role="",
    style="Professional"
):

    if style not in SUMMARY_STYLES:

        raise ValueError(
            "Invalid summary style."
        )

    target_role = sanitize_professional_text(
        target_role,
        150
    )

    payload = {
        "target_role": target_role or "Not specified",
        "writing_style": style,
        "resume_facts": context
    }

    return build_ai_prompt(
        "summary",
        payload
    )

# Generate and validate approved AI content
def generate_resume_intelligence(
    prompt,
    task,
    consent=False
):

    validators = {
        "feedback": validate_feedback_response,
        "summary": validate_summary_response
    }

    if task not in validators:

        return {
            "success": False,
            "message": "Invalid AI resume task."
        }

    response = generate_ai_content(
        prompt=prompt,
        consent=consent,
        task=task
        )

    if not response["success"]:

        return response

    try:

        validated = validators[task](
            response["content"]
        )

    except ValueError:

        return {
            "success": False,
            "error_type": "invalid_ai_response",
            "message": (
                "Gemini returned an unexpected "
                "response format. Please try again."
            ),
            "usage": response.get("usage", {})
        }

    return {
        "success": True,
        "version": AI_RESUME_VERSION,
        "task": task,
        "provider": response["provider"],
        "model": response["model"],
        "usage": response.get("usage", {}),
        "data": validated,
        "message": "AI resume intelligence generated.",
        "disclaimer": (
            "AI-generated content may contain errors. "
            "Verify every claim before using it "
            "in a resume or job application."
        )
    }
