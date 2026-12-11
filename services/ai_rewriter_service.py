
import json

from services.ai_service import (
    generate_ai_content
)

from services.ai_resume_service import (
    sanitize_professional_text,
    prepare_text_items
)

from utils.ai_response_validator import (
    validate_rewrite_response
)

from utils.ai_config import AIConfig

from utils.ai_prompts import build_ai_prompt


REWRITER_VERSION = "1.0"

MAX_CONTENT_LENGTH = 5000

CONTENT_TYPES = (
    "Professional summary",
    "Project description",
    "Work experience",
    "Achievement",
    "Resume bullet points",
    "General resume content"
)

WRITING_STYLES = (
    "Professional",
    "Concise",
    "Technical",
    "Fresher-friendly",
    "Action-oriented"
)

OUTPUT_FORMATS = (
    "Paragraph",
    "Bullet points"
)


# Prepare resume sections for selection
def extract_rewritable_sections(analysis):

    if not analysis or not analysis.get("success"):
        return {}

    profile = analysis.get(
        "professional_profile", {}
    ) or {}

    sections = {}

    summary = profile.get("summary", "")

    if isinstance(summary, str) and summary.strip():

        sections["Professional summary"] = (
            summary.strip()[:MAX_CONTENT_LENGTH]
        )

    for index, project in enumerate(
        profile.get("projects", [])[:10],
        start=1
    ):

        if not isinstance(project, dict):
            continue

        title = (
            project.get("possible_title")
            or f"Project {index}"
        )

        content = project.get(
            "source_text", ""
        )

        if isinstance(content, str) and content.strip():

            sections[
                f"Project {index} — {title}"
            ] = content.strip()[:MAX_CONTENT_LENGTH]

    for index, experience in enumerate(
        profile.get("experience", [])[:10],
        start=1
    ):

        if not isinstance(experience, dict):
            continue

        title = (
            experience.get("possible_heading")
            or f"Experience {index}"
        )

        content = experience.get(
            "source_text", ""
        )

        if isinstance(content, str) and content.strip():

            sections[
                f"Experience {index} — {title}"
            ] = content.strip()[:MAX_CONTENT_LENGTH]

    detected_sections = analysis.get(
        "sections", {}
    ) or {}

    for name, content in detected_sections.items():

        normalized_name = str(name).lower()

        if normalized_name not in {
            "summary",
            "experience",
            "projects",
            "achievements",
            "objective"
        }:
            continue

        if isinstance(content, str) and content.strip():

            sections[
                f"Section — {str(name).title()}"
            ] = content.strip()[:MAX_CONTENT_LENGTH]

    return sections


# Prepare job matching context
def prepare_job_context(match_result):

    if not match_result or not match_result.get(
        "success"
    ):

        raise ValueError(
            "Valid job matching results required."
        )

    overall = match_result.get("overall", {})

    job = match_result.get("job_analysis", {})

    return {
        "job_title": sanitize_professional_text(
            match_result.get("job_title", ""),
            150
        ),
        "company": sanitize_professional_text(
            match_result.get("company", ""),
            150
        ),
        "job_description": sanitize_professional_text(
            job.get("cleaned_text", ""),
            4000
        ),
        "matched_skills": prepare_text_items(
            overall.get("matched_skills", []),
            max_items=40
        ),
        "missing_skills": prepare_text_items(
            overall.get("missing_skills", []),
            max_items=40
        )
    }


# Validate rewriting inputs
def validate_rewrite_request(
    original_content,
    content_type,
    style,
    output_format
):

    if not isinstance(original_content, str):

        raise ValueError(
            "Valid original content is required."
        )

    original_content = original_content.strip()

    if len(original_content) < 20:

        raise ValueError(
            "Enter at least 20 characters "
            "of original resume content."
        )

    if len(original_content) > MAX_CONTENT_LENGTH:

        raise ValueError(
            "Original content is too long."
        )

    if content_type not in CONTENT_TYPES:

        raise ValueError(
            "Invalid content type."
        )

    if style not in WRITING_STYLES:

        raise ValueError(
            "Invalid writing style."
        )

    if output_format not in OUTPUT_FORMATS:

        raise ValueError(
            "Invalid output format."
        )


# Prepare approved rewriting information
def prepare_rewrite_payload(
    original_content,
    content_type,
    style,
    output_format,
    target_role="",
    additional_facts="",
    known_skills=None,
    job_context=None
):

    validate_rewrite_request(
        original_content,
        content_type,
        style,
        output_format
    )

    payload = {
        "original_content": sanitize_professional_text(
            original_content,
            MAX_CONTENT_LENGTH
        ),
        "content_type": content_type,
        "writing_style": style,
        "output_format": output_format,
        "target_role": sanitize_professional_text(
            target_role,
            150
        ) or "Not specified",
        "additional_verified_facts": (
            sanitize_professional_text(
                additional_facts,
                1500
            )
        ),
        "detected_resume_skills": prepare_text_items(
            known_skills or [],
            max_items=60
        )
    }

    if job_context:

        payload["job_context"] = job_context

    return payload


# Build centralized rewriting prompt
def build_rewrite_prompt(payload):

    task = (
        "job_tailoring"
        if payload.get("job_context")
        else "smart_rewrite"
    )

    return build_ai_prompt(
        task,
        payload
    )


# Generate rewritten resume content
def generate_rewritten_content(
    payload,
    consent=False
):

    if not isinstance(payload, dict):

        return {
            "success": False,
            "message": "Invalid rewriting information."
        }

    try:

        validate_rewrite_request(
            payload.get("original_content"),
            payload.get("content_type"),
            payload.get("writing_style"),
            payload.get("output_format")
        )

        prompt = build_rewrite_prompt(
            payload
        )

    except (ValueError, TypeError):

        return {
            "success": False,
            "message": "Invalid rewriting request."
        }

    if len(prompt) > AIConfig.MAX_INPUT_CHARACTERS:

        return {
            "success": False,
            "message": (
                "The combined input is too long. "
                "Shorten the resume content "
                "or job context."
            )
        }

    task = (
        "job_tailoring"
        if payload.get("job_context")
        else "smart_rewrite"
    )

    response = generate_ai_content(
        prompt=prompt,
        consent=consent,
        task=task
    )

    if not response["success"]:
        return response

    try:

        data = validate_rewrite_response(
            response["content"]
        )

    except ValueError:
        
        return {
            "success": False,
            "error_type": "invalid_ai_response",
            "message": (
                "Gemini returned an invalid "
                "rewriting response. Please try again."
            ),
            "usage": response.get("usage", {})
        }

    return {
        "success": True,
        "version": REWRITER_VERSION,
        "mode": (
            "job_tailoring"
            if payload.get("job_context")
            else "smart_rewrite"
        ),
        "original_content": payload["original_content"],
        "content_type": payload["content_type"],
        "writing_style": payload["writing_style"],
        "target_role": payload["target_role"],
        "provider": response["provider"],
        "model": response["model"],
        "usage": response.get("usage", {}),
        "data": data,
        "message": "Resume content improved successfully.",
        "disclaimer": (
            "Review all AI-generated content for "
            "accuracy before using it in your resume."
        )
    }
