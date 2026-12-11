
import json
import pytest

from unittest.mock import patch

from services.ai_resume_service import (
    sanitize_professional_text,
    prepare_resume_context,
    build_feedback_prompt,
    build_summary_prompt,
    generate_resume_intelligence
)

from utils.ai_response_validator import (
    parse_ai_json,
    validate_feedback_response,
    validate_summary_response
)


# Create sample resume analysis
def create_sample_analysis():

    return {
        "success": True,
        "cleaned_text": "Private full resume text.",
        "contacts": {
            "emails": ["person@example.com"]
        },
        "technical_skills": [
            "Python",
            "React.js",
            "MySQL"
        ],
        "soft_skills": [
            "Communication"
        ],
        "sections": {
            "skills": "Python, React.js",
            "projects": "Career platform"
        },
        "professional_profile": {
            "name": "Example Candidate",
            "education": [
                {
                    "degree": "Bachelor of Engineering",
                    "disciplines": [
                        "Computer Engineering"
                    ]
                }
            ],
            "experience": [],
            "projects": [
                {
                    "possible_title": "Career Platform",
                    "technologies_mentioned": [
                        "Python",
                        "Streamlit"
                    ]
                }
            ]
        },
        "ats_analysis": {
            "success": True,
            "score": 80,
            "recommendations": [
                {
                    "category": "Content",
                    "message": (
                        "Improve project descriptions."
                    )
                }
            ]
        }
    }


# Create valid feedback response
def create_feedback_data():

    return {
        "overall_assessment": (
            "Good technical foundation."
        ),
        "strengths": [
            "Python project experience."
        ],
        "improvements": [
            {
                "area": "Projects",
                "issue": "Limited outcome information.",
                "recommendation": (
                    "Describe verified project outcomes."
                ),
                "priority": "medium"
            }
        ],
        "ats_recommendations": [
            "Review section headings."
        ],
        "action_plan": [
            "Improve project descriptions."
        ]
    }


# Create valid summary response
def create_summary_data():

    return {
        "headline": "Engineering Graduate",
        "summary": (
            "Engineering graduate with "
            "practical Python project experience."
        ),
        "key_highlights": [
            "Python development"
        ],
        "review_notes": [
            "Verify all claims before use."
        ]
    }


# Test email redaction
def test_ai_email_removal():

    result = sanitize_professional_text(
        "Python person@example.com developer"
    )

    assert "person@example.com" not in result

    assert "Python" in result


# Test contact link redaction
def test_ai_url_removal():

    result = sanitize_professional_text(
        "Python https://example.com"
    )

    assert "https://" not in result


# Test phone redaction
def test_ai_phone_removal():

    result = sanitize_professional_text(
        "Contact +91 98765 43210"
    )

    assert "98765" not in result


# Test resume context preparation
def test_resume_context():

    context = prepare_resume_context(
        create_sample_analysis()
    )

    assert "Python" in context["technical_skills"]

    assert context["ats_score"] == 80

    assert context["projects"]

    assert context["education"]


# Test private fields exclusion
def test_private_fields_excluded():

    context = prepare_resume_context(
        create_sample_analysis()
    )

    content = json.dumps(context)

    assert "person@example.com" not in content

    assert "Example Candidate" not in content

    assert "Private full resume text" not in content

    assert "contacts" not in context

    assert "cleaned_text" not in context


# Test invalid resume analysis
def test_invalid_ai_resume():

    with pytest.raises(ValueError):

        prepare_resume_context({
            "success": False
        })


# Test missing ATS score
def test_missing_ai_ats():

    analysis = create_sample_analysis()

    analysis.pop("ats_analysis")

    context = prepare_resume_context(
        analysis
    )

    assert context["ats_score"] is None


# Test feedback prompt
def test_feedback_prompt():

    context = prepare_resume_context(
        create_sample_analysis()
    )

    prompt = build_feedback_prompt(
        context,
        "Python Developer"
    )

    assert "Python Developer" in prompt
    assert "response schema" in prompt
    assert "Candidate data:" in prompt


# Test summary prompt
def test_summary_prompt():

    context = prepare_resume_context(
        create_sample_analysis()
    )

    prompt = build_summary_prompt(
        context,
        "Software Developer",
        "Fresher-friendly"
    )

    assert "Software Developer" in prompt

    assert "Fresher-friendly" in prompt

    assert "response schema" in prompt


# Test invalid writing style
def test_invalid_summary_style():

    with pytest.raises(ValueError):

        build_summary_prompt(
            {},
            style="Invalid style"
        )


# Test valid JSON parsing
def test_parse_valid_ai_json():

    result = parse_ai_json(
        '{"summary": "Example summary"}'
    )

    assert result["summary"] == (
        "Example summary"
    )


# Test Markdown JSON fences
def test_parse_markdown_ai_json():

    result = parse_ai_json(
        '```json\n{"summary":"Example"}\n```'
    )

    assert result["summary"] == "Example"


# Test invalid JSON
def test_parse_invalid_ai_json():

    with pytest.raises(ValueError):

        parse_ai_json(
            "Invalid JSON response"
        )


# Test non-object JSON
def test_non_object_ai_json():

    with pytest.raises(ValueError):

        parse_ai_json(
            '["Python", "React"]'
        )


# Test valid feedback response
def test_valid_feedback_response():

    result = validate_feedback_response(
        json.dumps(
            create_feedback_data()
        )
    )

    assert result["strengths"]

    assert result["improvements"]

    assert result["action_plan"]


# Test missing feedback field
def test_missing_feedback_field():

    data = create_feedback_data()

    data.pop("overall_assessment")

    with pytest.raises(ValueError):

        validate_feedback_response(
            json.dumps(data)
        )


# Test invalid improvement priority
def test_invalid_improvement_priority():

    data = create_feedback_data()

    data["improvements"][0]["priority"] = (
        "urgent"
    )

    with pytest.raises(ValueError):

        validate_feedback_response(
            json.dumps(data)
        )


# Test invalid strengths type
def test_invalid_strengths_type():

    data = create_feedback_data()

    data["strengths"] = "Python"

    with pytest.raises(ValueError):

        validate_feedback_response(
            json.dumps(data)
        )


# Test valid professional summary
def test_valid_summary_response():

    result = validate_summary_response(
        json.dumps(
            create_summary_data()
        )
    )

    assert result["summary"]

    assert result["headline"]

    assert result["key_highlights"]


# Test empty summary
def test_empty_ai_summary():

    data = create_summary_data()

    data["summary"] = ""

    with pytest.raises(ValueError):

        validate_summary_response(
            json.dumps(data)
        )


# Test oversized summary
def test_oversized_ai_summary():

    data = create_summary_data()

    data["summary"] = "A" * 1501

    with pytest.raises(ValueError):

        validate_summary_response(
            json.dumps(data)
        )


# Test successful feedback integration
def test_feedback_generation():

    with patch(
        "services.ai_resume_service.generate_ai_content",
        return_value={
            "success": True,
            "provider": "Google Gemini",
            "model": "test-model",
            "content": json.dumps(
                create_feedback_data()
            ),
            "usage": {
                "total_tokens": 100
            }
        }
    ):

        result = generate_resume_intelligence(
            "Test feedback prompt",
            task="feedback",
            consent=True
        )

    assert result["success"]

    assert result["task"] == "feedback"

    assert result["data"]["strengths"]


# Test successful summary integration
def test_summary_generation():

    with patch(
        "services.ai_resume_service.generate_ai_content",
        return_value={
            "success": True,
            "provider": "Google Gemini",
            "model": "test-model",
            "content": json.dumps(
                create_summary_data()
            )
        }
    ):

        result = generate_resume_intelligence(
            "Test summary prompt",
            task="summary",
            consent=True
        )

    assert result["success"]

    assert result["data"]["summary"]


# Test invalid generated response
def test_invalid_generated_response():

    with patch(
        "services.ai_resume_service.generate_ai_content",
        return_value={
            "success": True,
            "content": "Unexpected response"
        }
    ):

        result = generate_resume_intelligence(
            "Test prompt",
            task="feedback",
            consent=True
        )

    assert not result["success"]

    assert result["error_type"] == (
        "invalid_ai_response"
    )


# Test API failure
def test_ai_resume_api_failure():

    with patch(
        "services.ai_resume_service.generate_ai_content",
        return_value={
            "success": False,
            "message": "API unavailable.",
            "error_type": "provider_error"
        }
    ):

        result = generate_resume_intelligence(
            "Test prompt",
            task="summary",
            consent=True
        )

    assert not result["success"]


# Test invalid AI task
def test_invalid_ai_resume_task():

    with patch(
        "services.ai_resume_service.generate_ai_content"
    ) as mock_generate:

        result = generate_resume_intelligence(
            "Test prompt",
            task="invalid",
            consent=True
        )

    assert not result["success"]

    mock_generate.assert_not_called()


def test_ai_resume_consent_forwarding():

    with patch(
        "services.ai_resume_service.generate_ai_content",
        return_value={
            "success": False,
            "message": "Consent required.",
            "error_type": "consent_required"
        }
    ) as mock_generate:

        result = generate_resume_intelligence(
            "Test prompt",
            task="feedback",
            consent=False
        )

    assert not result["success"]

    mock_generate.assert_called_once_with(
        prompt="Test prompt",
        consent=False,
        task="feedback"
    )