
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


# Validate personalized learning roadmap
def validate_roadmap_response(
    content,
    expected_weeks,
    weekly_hours
):

    data = parse_ai_json(content)

    plan = data.get("weekly_plan")

    if not isinstance(plan, list):

        raise ValueError(
            "Invalid weekly learning plan."
        )

    if len(plan) != expected_weeks:

        raise ValueError(
            "Incorrect number of roadmap weeks."
        )

    validated_plan = []

    for index, item in enumerate(plan, start=1):

        if not isinstance(item, dict):

            raise ValueError(
                "Invalid weekly roadmap entry."
            )

        week = item.get("week")

        hours = item.get("hours")

        if type(week) is not int or week != index:

            raise ValueError(
                "Invalid roadmap week number."
            )

        if (
            type(hours) is not int
            or hours <= 0
            or hours > weekly_hours
        ):

            raise ValueError(
                "Invalid weekly study hours."
            )

        validated_plan.append({

            "week": week,

            "focus": validate_text(
                item.get("focus"),
                "focus",
                200
            ),

            "topics": validate_text_list(
                item.get("topics"),
                "topics",
                max_items=10,
                max_length=300
            ),

            "practical_task": validate_text(
                item.get("practical_task"),
                "practical_task",
                1000
            ),

            "hours": hours,

            "checkpoint": validate_text(
                item.get("checkpoint"),
                "checkpoint",
                500
            )
        })

    return {
        "overview": validate_text(
            data.get("overview"),
            "overview",
            2000
        ),

        "learning_priorities": validate_text_list(
            data.get("learning_priorities"),
            "learning_priorities",
            max_items=20
        ),

        "weekly_plan": validated_plan,

        "portfolio_projects": validate_text_list(
            data.get("portfolio_projects"),
            "portfolio_projects",
            max_items=8
        ),

        "success_indicators": validate_text_list(
            data.get("success_indicators"),
            "success_indicators",
            max_items=10
        ),

        "review_notes": validate_text_list(
            data.get("review_notes"),
            "review_notes",
            max_items=8
        )
    }

# Validate career recommendations
def validate_career_recommendations_response(
    content,
    expected_role_ids
):

    data = parse_ai_json(content)

    recommendations = data.get(
        "career_recommendations"
    )

    if not isinstance(recommendations, list):

        raise ValueError(
            "Invalid career recommendations."
        )

    if len(recommendations) != len(expected_role_ids):

        raise ValueError(
            "Incorrect career recommendation count."
        )

    validated = []

    for index, item in enumerate(recommendations):

        if not isinstance(item, dict):

            raise ValueError(
                "Invalid career recommendation."
            )

        role_id = validate_text(
            item.get("role_id"),
            "role_id",
            100
        )

        if role_id != expected_role_ids[index]:

            raise ValueError(
                "Unexpected career role or ranking."
            )

        validated.append({
            "role_id": role_id,

            "why_it_fits": validate_text(
                item.get("why_it_fits"),
                "why_it_fits",
                2000
            ),

            "strengths_to_build_on": validate_text_list(
                item.get("strengths_to_build_on"),
                "strengths_to_build_on",
                max_items=8
            ),

            "development_areas": validate_text_list(
                item.get("development_areas"),
                "development_areas",
                max_items=8
            ),

            "first_steps": validate_text_list(
                item.get("first_steps"),
                "first_steps",
                max_items=8
            ),

            "tradeoffs": validate_text_list(
                item.get("tradeoffs"),
                "tradeoffs",
                max_items=6
            )
        })

    return {
        "career_overview": validate_text(
            data.get("career_overview"),
            "career_overview",
            2000
        ),

        "career_recommendations": validated,

        "transition_strategy": validate_text_list(
            data.get("transition_strategy"),
            "transition_strategy",
            max_items=10
        ),

        "next_30_days": validate_text_list(
            data.get("next_30_days"),
            "next_30_days",
            max_items=10
        ),

        "decision_questions": validate_text_list(
            data.get("decision_questions"),
            "decision_questions",
            max_items=8
        ),

        "review_notes": validate_text_list(
            data.get("review_notes"),
            "review_notes",
            max_items=8
        )
    }
    
# Validate career assessment guidance
def validate_assessment_response(content):

    data = parse_ai_json(content)

    priorities = data.get(
        "development_priorities"
    )

    if (
        not isinstance(priorities, list)
        or len(priorities) > 8
    ):

        raise ValueError(
            "Invalid development priorities."
        )

    validated_priorities = []

    for item in priorities:

        if not isinstance(item, dict):

            raise ValueError(
                "Invalid development priority."
            )

        priority = item.get("priority")

        if priority not in (
            "high",
            "medium",
            "low"
        ):

            raise ValueError(
                "Invalid priority level."
            )

        validated_priorities.append({

            "area": validate_text(
                item.get("area"),
                "area",
                200
            ),

            "reason": validate_text(
                item.get("reason"),
                "reason",
                1000
            ),

            "action": validate_text(
                item.get("action"),
                "action",
                1000
            ),

            "priority": priority
        })

    return {
        "assessment_overview": validate_text(
            data.get("assessment_overview"),
            "assessment_overview",
            2000
        ),

        "strengths": validate_text_list(
            data.get("strengths"),
            "strengths",
            max_items=8
        ),

        "development_priorities": validated_priorities,

        "next_steps": validate_text_list(
            data.get("next_steps"),
            "next_steps",
            max_items=8
        ),

        "practical_tasks": validate_text_list(
            data.get("practical_tasks"),
            "practical_tasks",
            max_items=8
        ),

        "progress_indicators": validate_text_list(
            data.get("progress_indicators"),
            "progress_indicators",
            max_items=8
        ),

        "review_notes": validate_text_list(
            data.get("review_notes"),
            "review_notes",
            max_items=8
        )
    }
    
    
# Validate generated interview questions
def validate_interview_questions_response(
    content,
    expected_count,
    expected_difficulty,
    allowed_categories
):

    data = parse_ai_json(content)

    questions = data.get("questions")

    if (
        not isinstance(questions, list)
        or len(questions) != expected_count
    ):

        raise ValueError(
            "Incorrect interview question count."
        )

    validated_questions = []

    seen_questions = set()

    for index, item in enumerate(
        questions,
        start=1
    ):

        if not isinstance(item, dict):

            raise ValueError(
                "Invalid interview question."
            )

        number = item.get("question_number")

        if (
            type(number) is not int
            or number != index
        ):

            raise ValueError(
                "Invalid question numbering."
            )

        category = item.get("category")

        if category not in allowed_categories:

            raise ValueError(
                "Invalid interview question category."
            )

        difficulty = item.get("difficulty")

        if difficulty != expected_difficulty:

            raise ValueError(
                "Incorrect interview question difficulty."
            )

        question = validate_text(
            item.get("question"),
            "question",
            1500
        )

        normalized = " ".join(
            question.casefold().split()
        )

        if normalized in seen_questions:

            raise ValueError(
                "Duplicate interview question."
            )

        seen_questions.add(normalized)

        expected_topics = validate_text_list(
            item.get("expected_topics"),
            "expected_topics",
            max_items=8,
            max_length=250
        )

        if not expected_topics:

            raise ValueError(
                "Evaluation topics are required."
            )

        validated_questions.append({

            "question_number": number,

            "category": category,

            "difficulty": difficulty,

            "question": question,

            "focus_area": validate_text(
                item.get("focus_area"),
                "focus_area",
                200
            ),

            "expected_topics": expected_topics,

            "evaluation_guidance": validate_text(
                item.get("evaluation_guidance"),
                "evaluation_guidance",
                1000
            )
        })

    if (
        len(allowed_categories) > 1
        and expected_count >= len(allowed_categories)
    ):

        generated_categories = {
            item["category"]
            for item in validated_questions
        }

        if not set(allowed_categories).issubset(
            generated_categories
        ):

            raise ValueError(
                "Mixed interview categories are incomplete."
            )

    return {

        "interview_overview": validate_text(
            data.get("interview_overview"),
            "interview_overview",
            2000
        ),

        "questions": validated_questions,

        "preparation_notes": validate_text_list(
            data.get("preparation_notes"),
            "preparation_notes",
            max_items=5
        )
    }