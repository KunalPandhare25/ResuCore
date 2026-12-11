
import json
import pytest

from unittest.mock import patch

from services.ai_rewriter_service import (
    extract_rewritable_sections,
    prepare_job_context,
    validate_rewrite_request,
    prepare_rewrite_payload,
    build_rewrite_prompt,
    generate_rewritten_content
)

from utils.ai_response_validator import (
    validate_rewrite_response
)


# Create sample rewriting payload
def create_payload():

    return prepare_rewrite_payload(
        original_content=(
            "Developed a web application "
            "using Python and React."
        ),
        content_type="Project description",
        style="Professional",
        output_format="Paragraph",
        target_role="Software Developer",
        known_skills=["Python", "React"]
    )


# Create sample AI output
def create_rewrite_data():

    return {
        "rewritten_content": (
            "Developed a web application "
            "using Python and React."
        ),
        "improvements": [
            "Improved professional wording."
        ],
        "highlighted_skills": [
            "Python",
            "React"
        ],
        "suggested_action_verbs": [
            "Developed"
        ],
        "potential_skill_gaps": [],
        "review_notes": [
            "Verify all claims."
        ]
    }


# Create sample saved job result
def create_job_result():

    return {
        "success": True,
        "job_title": "Python Developer",
        "company": "Example Company",
        "overall": {
            "matched_skills": ["Python"],
            "missing_skills": ["Docker", "AWS"]
        },
        "job_analysis": {
            "cleaned_text": (
                "Seeking a Python developer "
                "with Docker and AWS knowledge."
            )
        }
    }


# Test valid original content
def test_valid_rewrite_request():

    validate_rewrite_request(
        "Developed a Python web application.",
        "Project description",
        "Professional",
        "Paragraph"
    )


# Test empty original content
def test_empty_rewrite_content():

    with pytest.raises(ValueError):

        validate_rewrite_request(
            "",
            "Project description",
            "Professional",
            "Paragraph"
        )


# Test short original content
def test_short_rewrite_content():

    with pytest.raises(ValueError):

        validate_rewrite_request(
            "Python",
            "Project description",
            "Professional",
            "Paragraph"
        )


# Test oversized original content
def test_oversized_rewrite_content():

    with pytest.raises(ValueError):

        validate_rewrite_request(
            "A" * 5001,
            "Project description",
            "Professional",
            "Paragraph"
        )


# Test invalid content type
def test_invalid_content_type():

    with pytest.raises(ValueError):

        validate_rewrite_request(
            "Developed a Python web application.",
            "Invalid type",
            "Professional",
            "Paragraph"
        )


# Test invalid writing style
def test_invalid_rewrite_style():

    with pytest.raises(ValueError):

        validate_rewrite_request(
            "Developed a Python web application.",
            "Project description",
            "Invalid style",
            "Paragraph"
        )


# Test invalid output format
def test_invalid_output_format():

    with pytest.raises(ValueError):

        validate_rewrite_request(
            "Developed a Python web application.",
            "Project description",
            "Professional",
            "Invalid format"
        )


# Test saved summary extraction
def test_extract_summary_section():

    sections = extract_rewritable_sections({
        "success": True,
        "professional_profile": {
            "summary": "Python developer."
        }
    })

    assert sections[
        "Professional summary"
    ] == "Python developer."


# Test saved project extraction
def test_extract_project_section():

    sections = extract_rewritable_sections({
        "success": True,
        "professional_profile": {
            "projects": [
                {
                    "possible_title": "TicketFlow",
                    "source_text": (
                        "Developed a support platform."
                    )
                }
            ]
        }
    })

    assert sections[
        "Project 1 — TicketFlow"
    ] == "Developed a support platform."


# Test saved experience extraction
def test_extract_experience_section():

    sections = extract_rewritable_sections({
        "success": True,
        "professional_profile": {
            "experience": [
                {
                    "possible_heading": "Internship",
                    "source_text": (
                        "Developed frontend components."
                    )
                }
            ]
        }
    })

    assert sections[
        "Experience 1 — Internship"
    ]


# Test invalid saved analysis
def test_invalid_saved_analysis():

    assert extract_rewritable_sections({
        "success": False
    }) == {}


# Test job context preparation
def test_prepare_job_context():

    context = prepare_job_context(
        create_job_result()
    )

    assert context["job_title"] == (
        "Python Developer"
    )

    assert "Python" in context[
        "matched_skills"
    ]

    assert "Docker" in context[
        "missing_skills"
    ]


# Test invalid job context
def test_invalid_job_context():

    with pytest.raises(ValueError):

        prepare_job_context({
            "success": False
        })


# Test rewriting payload
def test_prepare_rewrite_payload():

    payload = create_payload()

    assert payload["writing_style"] == (
        "Professional"
    )

    assert payload["output_format"] == (
        "Paragraph"
    )

    assert "Python" in payload[
        "detected_resume_skills"
    ]


# Test contact information removal
def test_rewriter_contact_removal():

    payload = prepare_rewrite_payload(
        original_content=(
            "Developed Python applications. "
            "Contact person@example.com"
        ),
        content_type="Project description",
        style="Professional",
        output_format="Paragraph",
        additional_facts=(
            "Portfolio https://example.com"
        )
    )

    content = json.dumps(payload)

    assert "person@example.com" not in content

    assert "https://example.com" not in content


# Test job-specific payload
def test_job_tailoring_payload():

    context = prepare_job_context(
        create_job_result()
    )

    payload = prepare_rewrite_payload(
        original_content=(
            "Developed Python web applications."
        ),
        content_type="Project description",
        style="Technical",
        output_format="Bullet points",
        job_context=context
    )

    assert payload["job_context"][
        "missing_skills"
    ] == ["Docker", "AWS"]


# Test prompt restrictions
def test_rewrite_prompt():

    prompt = build_rewrite_prompt(
        create_payload()
    )

    assert "Preserve the original meaning and verified facts" in prompt

    assert "Do not invent" in prompt

    assert "response schema" in prompt

    assert "Candidate data:" in prompt


# Test tailoring prompt
def test_tailoring_prompt():

    payload = create_payload()

    payload["job_context"] = (
        prepare_job_context(
            create_job_result()
        )
    )

    prompt = build_rewrite_prompt(
        payload
    )

    assert "Docker" in prompt

    assert "AWS" in prompt

    assert (
        "Do not add missing job skills"
        in prompt
    )


# Test valid AI rewriting response
def test_valid_rewrite_response():

    result = validate_rewrite_response(
        json.dumps(
            create_rewrite_data()
        )
    )

    assert result["rewritten_content"]

    assert result["improvements"]


# Test missing rewritten content
def test_missing_rewritten_content():

    data = create_rewrite_data()

    data.pop("rewritten_content")

    with pytest.raises(ValueError):

        validate_rewrite_response(
            json.dumps(data)
        )


# Test invalid skill list
def test_invalid_rewritten_skills():

    data = create_rewrite_data()

    data["highlighted_skills"] = "Python"

    with pytest.raises(ValueError):

        validate_rewrite_response(
            json.dumps(data)
        )


# Test successful rewrite generation
def test_successful_rewrite_generation():

    with patch(
        "services.ai_rewriter_service.generate_ai_content",
        return_value={
            "success": True,
            "provider": "Google Gemini",
            "model": "test-model",
            "content": json.dumps(
                create_rewrite_data()
            ),
            "usage": {
                "total_tokens": 100
            }
        }
    ):

        result = generate_rewritten_content(
            create_payload(),
            consent=True
        )

    assert result["success"]

    assert result["mode"] == "smart_rewrite"

    assert result["data"][
        "rewritten_content"
    ]


# Test successful job tailoring
def test_successful_job_tailoring():

    payload = create_payload()

    payload["job_context"] = (
        prepare_job_context(
            create_job_result()
        )
    )

    with patch(
        "services.ai_rewriter_service.generate_ai_content",
        return_value={
            "success": True,
            "provider": "Google Gemini",
            "model": "test-model",
            "content": json.dumps(
                create_rewrite_data()
            )
        }
    ):

        result = generate_rewritten_content(
            payload,
            consent=True
        )

    assert result["success"]

    assert result["mode"] == "job_tailoring"


# Test invalid AI response
def test_invalid_rewrite_generation():

    with patch(
        "services.ai_rewriter_service.generate_ai_content",
        return_value={
            "success": True,
            "content": "Invalid JSON"
        }
    ):

        result = generate_rewritten_content(
            create_payload(),
            consent=True
        )

    assert not result["success"]

    assert result["error_type"] == (
        "invalid_ai_response"
    )


# Test consent and API failure forwarding
def test_rewrite_consent_forwarding():

    with patch(
        "services.ai_rewriter_service.generate_ai_content",
        return_value={
            "success": False,
            "error_type": "consent_required",
            "message": "Consent required."
        }
    ) as mock_generate:

        result = generate_rewritten_content(
            create_payload(),
            consent=False
        )

    assert not result["success"]

    assert result["error_type"] == (
        "consent_required"
    )

    assert (
        mock_generate.call_args.kwargs[
            "consent"
        ] is False
    )
