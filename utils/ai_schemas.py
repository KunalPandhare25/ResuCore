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


# Personalized learning roadmap schema
ROADMAP_SCHEMA = object_schema({

    "overview": string_schema(),

    "learning_priorities": text_list_schema(),

    "weekly_plan": {
        "type": "array",
        "items": object_schema({

            "week": {
                "type": "integer"
            },

            "focus": string_schema(),

            "topics": text_list_schema(),

            "practical_task": string_schema(),

            "hours": {
                "type": "integer"
            },

            "checkpoint": string_schema()
        })
    },

    "portfolio_projects": text_list_schema(),

    "success_indicators": text_list_schema(),

    "review_notes": text_list_schema()
})


# Career recommendation schema
CAREER_RECOMMENDATION_SCHEMA = object_schema({

    "career_overview": string_schema(),

    "career_recommendations": {
        "type": "array",
        "items": object_schema({

            "role_id": string_schema(),

            "why_it_fits": string_schema(),

            "strengths_to_build_on": text_list_schema(),

            "development_areas": text_list_schema(),

            "first_steps": text_list_schema(),

            "tradeoffs": text_list_schema()
        })
    },

    "transition_strategy": text_list_schema(),

    "next_30_days": text_list_schema(),

    "decision_questions": text_list_schema(),

    "review_notes": text_list_schema()
})


# Career assessment guidance schema
ASSESSMENT_SCHEMA = object_schema({

    "assessment_overview": string_schema(),

    "strengths": text_list_schema(),

    "development_priorities": {
        "type": "array",
        "items": object_schema({

            "area": string_schema(),

            "reason": string_schema(),

            "action": string_schema(),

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

    "next_steps": text_list_schema(),

    "practical_tasks": text_list_schema(),

    "progress_indicators": text_list_schema(),

    "review_notes": text_list_schema()
})

# Interview question generation schema
INTERVIEW_QUESTION_SCHEMA = object_schema({

    "interview_overview": string_schema(),

    "questions": {
        "type": "array",

        "items": object_schema({

            "question_number": {
                "type": "integer"
            },

            "category": {
                "type": "string",
                "enum": [
                    "technical",
                    "hr",
                    "behavioral",
                    "project"
                ]
            },

            "difficulty": {
                "type": "string",
                "enum": [
                    "Beginner",
                    "Intermediate",
                    "Advanced"
                ]
            },

            "question": string_schema(),

            "focus_area": string_schema(),

            "expected_topics": text_list_schema(),

            "evaluation_guidance": string_schema()
        })
    },

    "preparation_notes": text_list_schema()
})

# Interview answer evaluation schema
INTERVIEW_EVALUATION_SCHEMA = object_schema({

    "assessment": string_schema(),

    "scores": object_schema({

        "relevance": {
            "type": "integer"
        },

        "accuracy": {
            "type": "integer"
        },

        "completeness": {
            "type": "integer"
        },

        "clarity": {
            "type": "integer"
        }
    }),

    "strengths": text_list_schema(),

    "improvements": text_list_schema(),

    "missing_topics": text_list_schema(),

    "improved_answer": string_schema(),

    "learning_recommendations": text_list_schema()
})

# Personalized interview improvement schema
INTERVIEW_IMPROVEMENT_SCHEMA = object_schema({

    "overview": string_schema(),

    "learning_priorities": text_list_schema(),

    "daily_plan": {

        "type": "array",

        "items": object_schema({

            "day": {
                "type": "integer"
            },

            "focus": string_schema(),

            "study_task": string_schema(),

            "practice_question": string_schema(),

            "checkpoint": string_schema()
        })
    },

    "answering_strategies": text_list_schema(),

    "success_indicators": text_list_schema(),

    "review_notes": text_list_schema()
})


# Personalized career insights schema
CAREER_INSIGHTS_SCHEMA = object_schema({

    "overview": string_schema(),

    "priorities": {

        "type": "array",

        "items": object_schema({

            "action_id": string_schema(),

            "title": string_schema(),

            "rationale": string_schema(),

            "steps": text_list_schema(),

            "checkpoint": string_schema()
        })
    },

    "review_notes": text_list_schema()
})


# Map AI tasks to response schemas
AI_SCHEMAS = {

    "feedback": FEEDBACK_SCHEMA,

    "summary": SUMMARY_SCHEMA,

    "smart_rewrite": REWRITE_SCHEMA,

    "job_tailoring": REWRITE_SCHEMA,

    "learning_roadmap": ROADMAP_SCHEMA,

    "career_recommendations": CAREER_RECOMMENDATION_SCHEMA,

    "reality_check": ASSESSMENT_SCHEMA,

    "job_readiness": ASSESSMENT_SCHEMA,
    
    "interview_questions": INTERVIEW_QUESTION_SCHEMA,
    
    "interview_evaluation": INTERVIEW_EVALUATION_SCHEMA,
    
    "interview_improvement": INTERVIEW_IMPROVEMENT_SCHEMA,
    
    "career_insights": CAREER_INSIGHTS_SCHEMA,
}


# Retrieve schema for selected task
def get_ai_schema(task):

    if task not in AI_SCHEMAS:

        raise ValueError(
            "Unsupported AI task."
        )

    return AI_SCHEMAS[task]