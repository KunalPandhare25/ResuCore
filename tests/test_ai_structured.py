import json
import pytest

from utils.ai_schemas import (
    get_ai_schema
)

from utils.ai_prompts import (
    build_ai_prompt
)


def test_feedback_schema():

    schema = get_ai_schema("feedback")

    assert "overall_assessment" in schema["required"]

    assert "improvements" in schema["required"]


def test_summary_schema():

    schema = get_ai_schema("summary")

    assert "headline" in schema["required"]

    assert "summary" in schema["required"]


def test_rewrite_schema():

    schema = get_ai_schema("smart_rewrite")

    assert "rewritten_content" in schema["required"]


def test_tailoring_schema():

    assert get_ai_schema(
        "job_tailoring"
    ) == get_ai_schema(
        "smart_rewrite"
    )


def test_invalid_schema():

    with pytest.raises(ValueError):

        get_ai_schema("invalid")


def test_centralized_feedback_prompt():

    prompt = build_ai_prompt(
        "feedback",
        {"skills": ["Python"]}
    )

    assert "Python" in prompt

    assert "Candidate data:" in prompt


def test_centralized_summary_prompt():

    prompt = build_ai_prompt(
        "summary",
        {"target_role": "Developer"}
    )

    assert "Developer" in prompt


def test_invalid_prompt_task():

    with pytest.raises(ValueError):

        build_ai_prompt("invalid", {})


def test_invalid_prompt_payload():

    with pytest.raises(ValueError):

        build_ai_prompt("summary", None)


def test_exact_payload_preview():

    payload = {
        "target_role": "Python Developer",
        "skills": ["Python", "MySQL"]
    }

    prompt = build_ai_prompt(
        "feedback",
        payload
    )

    parsed = json.loads(
        prompt.split("Candidate data:", 1)[1]
    )

    assert parsed == payload


def test_structured_sdk_configuration():

    from google.genai import types

    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_json_schema=get_ai_schema(
            "summary"
        )
    )

    assert config.response_mime_type == (
        "application/json"
    )


def test_priority_schema():

    schema = get_ai_schema("feedback")

    priority = schema["properties"][
        "improvements"
    ]["items"]["properties"]["priority"]

    assert priority["enum"] == [
        "high",
        "medium",
        "low"
    ]