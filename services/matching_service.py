
from services.similarity_service import (
    calculate_text_similarity
)

from services.semantic_service import (
    calculate_semantic_similarity
)

from services.compatibility_service import (
    build_compatibility_intelligence
)


MATCH_VERSION = "3.0"


# Compare two skill collections
def compare_skills(resume_skills, job_skills):

    resume_set = set(resume_skills)

    job_set = set(job_skills)

    matched = sorted(
        resume_set.intersection(job_set)
    )

    missing = sorted(
        job_set.difference(resume_set)
    )

    additional = sorted(
        resume_set.difference(job_set)
    )

    percentage = (
        round(
            len(matched) / len(job_set) * 100,
            1
        )
        if job_set else None
    )

    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "additional_skills": additional,
        "matched_count": len(matched),
        "missing_count": len(missing),
        "job_skill_count": len(job_set),
        "resume_skill_count": len(resume_set),
        "percentage": percentage
    }


# Classify keyword alignment
def classify_match(percentage):

    if percentage is None:
        return "Insufficient skill information"

    if percentage >= 80:
        return "Strong skill alignment"

    if percentage >= 60:
        return "Partial skill alignment"

    if percentage >= 40:
        return "Developing skill alignment"

    return "Limited skill alignment"


# Compare individual skill categories
def compare_skill_categories(
    resume_skills,
    job_categories
):

    categories = []

    for category, skills in job_categories.items():

        if not skills:
            continue

        result = compare_skills(
            resume_skills,
            skills
        )

        categories.append({
            "category": category,
            **result
        })

    return categories


# Generate matching recommendations
def generate_recommendations(
    overall,
    technical,
    soft
):

    recommendations = []

    if overall["percentage"] is None:

        recommendations.append({
            "title": "Insufficient skill information",
            "message": (
                "No recognized skills were detected in "
                "the job description. Review the original "
                "requirements manually."
            ),
            "type": "information"
        })

        return recommendations

    if overall["matched_skills"]:

        recommendations.append({
            "title": "Highlight matching skills",
            "message": (
                "Emphasize relevant skills in your "
                "projects and experience where you "
                "have genuinely used them."
            ),
            "skills": overall["matched_skills"],
            "type": "strength"
        })

    if technical["missing_skills"]:

        recommendations.append({
            "title": "Review technical skill gaps",
            "message": (
                "These job-related skills were not "
                "detected in your resume. Verify your "
                "experience and consider relevant learning."
            ),
            "skills": technical["missing_skills"],
            "type": "improvement"
        })

    if soft["missing_skills"]:

        recommendations.append({
            "title": "Review professional skills",
            "message": (
                "Consider demonstrating these abilities "
                "through genuine examples if applicable."
            ),
            "skills": soft["missing_skills"],
            "type": "improvement"
        })

    if not overall["missing_skills"]:

        recommendations.append({
            "title": "All recognized job skills matched",
            "message": (
                "Your resume mentions every recognized "
                "job skill. Review experience and other "
                "requirements separately."
            ),
            "type": "strength"
        })

    return recommendations


# Generate complete job match
def match_resume_to_job(
    resume_analysis,
    job_analysis,
    include_semantic=True
):

    if not resume_analysis or not resume_analysis.get(
        "success"
    ):

        return {
            "success": False,
            "message": "A valid resume analysis is required."
        }

    if not job_analysis or not job_analysis.get(
        "success"
    ):

        return {
            "success": False,
            "message": "A valid job description is required."
        }

    overall = compare_skills(
        resume_analysis.get("skills", []),
        job_analysis.get("skills", [])
    )

    technical = compare_skills(
        resume_analysis.get("technical_skills", []),
        job_analysis.get("technical_skills", [])
    )

    soft = compare_skills(
        resume_analysis.get("soft_skills", []),
        job_analysis.get("soft_skills", [])
    )

    categories = compare_skill_categories(
        resume_analysis.get("skills", []),
        job_analysis.get("categorized_skills", {})
    )

    recommendations = generate_recommendations(
        overall,
        technical,
        soft
    )

    resume_text = resume_analysis.get(
        "cleaned_text",
        ""
    )

    job_text = job_analysis.get(
        "cleaned_text",
        ""
    )

    lexical_result = calculate_text_similarity(
        resume_text,
        job_text
    )

    if include_semantic:

        semantic_result = (
            calculate_semantic_similarity(
                resume_text,
                job_text
            )
        )

    else:

        semantic_result = {
            "success": False,
            "score": None,
            "message": (
                "Semantic matching was not enabled."
            )
        }

    # Prepare complete matching result
    result = {
        "success": True,
        "version": MATCH_VERSION,
        "job_title": job_analysis["job_title"],
        "company": job_analysis["company"],
        "keyword_match": overall["percentage"],
        "rating": classify_match(
            overall["percentage"]
        ),
        "overall": overall,
        "technical": technical,
        "soft": soft,
        "categories": categories,
        "lexical_similarity": lexical_result,
        "semantic_similarity": semantic_result,
        "recommendations": recommendations,
        "job_analysis": job_analysis,
        "disclaimer": (
            "These scores measure recognized skill "
            "overlap and text similarity. They do not "
            "predict hiring outcomes or verify "
            "complete job eligibility."
        )
    }

    # Generate weighted compatibility analysis
    result["compatibility"] = (
        build_compatibility_intelligence(result)
    )

    return result
