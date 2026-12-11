
import json
import re


MAX_RESPONSE_LENGTH = 30000


# Parse generated JSON
def parse_ai_json(content):

    if not isinstance(content, str):

        raise ValueError(
            "AI response must contain text."
        )

    if len(content) > MAX_RESPONSE_LENGTH:

        raise ValueError(
            "AI response exceeds allowed length."
        )

    content = content.strip()

    content = re.sub(
        r"^```(?:json)?\s*",
        "",
        content,
        flags=re.IGNORECASE
    )

    content = re.sub(
        r"\s*```$",
        "",
        content
    )

    try:

        result = json.loads(content)

    except json.JSONDecodeError as error:

        raise ValueError(
            "AI returned invalid JSON."
        ) from error

    if not isinstance(result, dict):

        raise ValueError(
            "AI response must be a JSON object."
        )

    return result


# Validate individual text field
def validate_text(
    value,
    field,
    max_length=2000
):

    if not isinstance(value, str):

        raise ValueError(
            f"Invalid field: {field}."
        )

    value = value.strip()

    if not value:

        raise ValueError(
            f"Empty field: {field}."
        )

    if len(value) > max_length:

        raise ValueError(
            f"Field is too long: {field}."
        )

    return value


# Validate list of text values
def validate_text_list(
    values,
    field,
    max_items=10,
    max_length=1000
):

    if not isinstance(values, list):

        raise ValueError(
            f"Invalid list: {field}."
        )

    if len(values) > max_items:

        raise ValueError(
            f"Too many items: {field}."
        )

    return [

        validate_text(
            item,
            field,
            max_length
        )

        for item in values
    ]


# Validate resume improvement items
def validate_improvements(values):

    if not isinstance(values, list):

        raise ValueError(
            "Invalid improvements list."
        )

    if len(values) > 10:

        raise ValueError(
            "Too many improvement items."
        )

    improvements = []

    for item in values:

        if not isinstance(item, dict):

            raise ValueError(
                "Invalid improvement item."
            )

        priority = validate_text(
            item.get("priority"),
            "priority",
            20
        ).lower()

        if priority not in {
            "high",
            "medium",
            "low"
        }:

            raise ValueError(
                "Invalid improvement priority."
            )

        improvements.append({
            "area": validate_text(
                item.get("area"),
                "area",
                150
            ),
            "issue": validate_text(
                item.get("issue"),
                "issue",
                1000
            ),
            "recommendation": validate_text(
                item.get("recommendation"),
                "recommendation",
                1000
            ),
            "priority": priority
        })

    return improvements


# Validate resume feedback response
def validate_feedback_response(content):

    data = parse_ai_json(content)

    return {
        "overall_assessment": validate_text(
            data.get("overall_assessment"),
            "overall_assessment"
        ),
        "strengths": validate_text_list(
            data.get("strengths"),
            "strengths"
        ),
        "improvements": validate_improvements(
            data.get("improvements")
        ),
        "ats_recommendations": validate_text_list(
            data.get("ats_recommendations"),
            "ats_recommendations"
        ),
        "action_plan": validate_text_list(
            data.get("action_plan"),
            "action_plan"
        )
    }


# Validate professional summary response
def validate_summary_response(content):

    data = parse_ai_json(content)

    return {
        "summary": validate_text(
            data.get("summary"),
            "summary",
            1500
        ),
        "headline": validate_text(
            data.get("headline"),
            "headline",
            200
        ),
        "key_highlights": validate_text_list(
            data.get("key_highlights"),
            "key_highlights",
            max_items=8,
            max_length=300
        ),
        "review_notes": validate_text_list(
            data.get("review_notes"),
            "review_notes",
            max_items=5
        )
    }


# Validate rewritten resume response
def validate_rewrite_response(content):

    data = parse_ai_json(content)

    return {
        "rewritten_content": validate_text(
            data.get("rewritten_content"),
            "rewritten_content",
            6000
        ),
        "improvements": validate_text_list(
            data.get("improvements"),
            "improvements",
            max_items=8,
            max_length=500
        ),
        "highlighted_skills": validate_text_list(
            data.get("highlighted_skills"),
            "highlighted_skills",
            max_items=30,
            max_length=150
        ),
        "suggested_action_verbs": validate_text_list(
            data.get("suggested_action_verbs"),
            "suggested_action_verbs",
            max_items=10,
            max_length=100
        ),
        "potential_skill_gaps": validate_text_list(
            data.get("potential_skill_gaps"),
            "potential_skill_gaps",
            max_items=30,
            max_length=150
        ),
        "review_notes": validate_text_list(
            data.get("review_notes"),
            "review_notes",
            max_items=8,
            max_length=500
        )
    }
