# Create reusable string schema
def string_schema():

    return {
        "type": "string"
    }


# Create reusable text list schema
def text_list_schema():

    return {
        "type": "array",
        "items": string_schema()
    }


# Create reusable object schema
def object_schema(properties):

    return {
        "type": "object",
        "properties": properties,
        "required": list(properties.keys())
    }


# Resume feedback schema
FEEDBACK_SCHEMA = object_schema({

    "overall_assessment": string_schema(),

    "strengths": text_list_schema(),

    "improvements": {
        "type": "array",
        "items": object_schema({
            "area": string_schema(),
            "issue": string_schema(),
            "recommendation": string_schema(),
            "priority": {
                "type": "string",
                "enum": [
                    "high",
                    "medium",
                    "low"
                ]
            }
        })
    },

    "ats_recommendations": text_list_schema(),

    "action_plan": text_list_schema()
})


# Professional summary schema
SUMMARY_SCHEMA = object_schema({

    "headline": string_schema(),

    "summary": string_schema(),

    "key_highlights": text_list_schema(),

    "review_notes": text_list_schema()
})


# Resume rewriting schema
REWRITE_SCHEMA = object_schema({

    "rewritten_content": string_schema(),

    "improvements": text_list_schema(),

    "highlighted_skills": text_list_schema(),

    "suggested_action_verbs": text_list_schema(),

    "potential_skill_gaps": text_list_schema(),

    "review_notes": text_list_schema()
})


# Map AI tasks to response schemas
AI_SCHEMAS = {

    "feedback": FEEDBACK_SCHEMA,

    "summary": SUMMARY_SCHEMA,

    "smart_rewrite": REWRITE_SCHEMA,

    "job_tailoring": REWRITE_SCHEMA
}


# Retrieve schema for selected task
def get_ai_schema(task):

    if task not in AI_SCHEMAS:

        raise ValueError(
            "Unsupported AI task."
        )

    return AI_SCHEMAS[task]