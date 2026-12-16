from statistics import mean


PERFORMANCE_VERSION = "1.0"


DIMENSIONS = (
    "relevance",
    "accuracy",
    "completeness",
    "clarity"
)


DIMENSION_RECOMMENDATIONS = {

    "relevance": (
        "Answer the interviewer's question directly "
        "before providing additional details."
    ),

    "accuracy": (
        "Revise fundamental concepts and verify "
        "technical explanations through practice."
    ),

    "completeness": (
        "Include definitions, explanations and "
        "relevant practical examples."
    ),

    "clarity": (
        "Structure answers logically and use "
        "clear professional language."
    )
}


# Calculate average score
def calculate_average(values):

    if not values:
        return None

    return round(mean(values), 1)


# Calculate percentage
def calculate_percentage(part, total):

    if total == 0:
        return 0

    return round(part / total * 100, 1)


# Retrieve evaluated interview answers
def get_evaluated_answers(session):

    return [

        record

        for record in session["answers"]

        if record["status"] == "answered"

        and record["evaluation"] is not None
    ]


# Analyze individual evaluation dimensions
def analyze_dimensions(evaluated_answers):

    result = []

    for dimension in DIMENSIONS:

        scores = [

            record["evaluation"]["scores"][dimension]

            for record in evaluated_answers
        ]

        average = calculate_average(scores)

        result.append({

            "dimension": dimension,

            "score": average,

            "percentage": (
                round(average * 10, 1)

                if average is not None

                else None
            )
        })

    return result


# Analyze interview question categories
def analyze_categories(session):

    categories = {}

    records = {

        record["question_number"]: record

        for record in session["answers"]
    }

    for question in session["questions"]:

        category = question["category"]

        if category not in categories:

            categories[category] = {

                "category": category,

                "total_questions": 0,

                "answered": 0,

                "skipped": 0,

                "evaluated": 0,

                "scores": []
            }

        result = categories[category]

        result["total_questions"] += 1

        record = records.get(
            question["question_number"]
        )

        if record is None:
            continue

        if record["status"] == "skipped":

            result["skipped"] += 1

            continue

        result["answered"] += 1

        evaluation = record["evaluation"]

        if evaluation is not None:

            result["evaluated"] += 1

            result["scores"].append(
                evaluation["overall_score"]
            )

    for result in categories.values():

        result["average_score"] = calculate_average(
            result.pop("scores")
        )

    return list(categories.values())


# Identify lower-scoring interview topics
def identify_learning_priorities(session):

    questions = {

        item["question_number"]: item

        for item in session["questions"]
    }

    priorities = []

    for record in get_evaluated_answers(session):

        evaluation = record["evaluation"]

        question = questions[
            record["question_number"]
        ]

        score = evaluation["overall_score"]

        if score >= 70 and not evaluation["missing_topics"]:
            continue

        priorities.append({

            "question_number": record["question_number"],

            "category": question["category"],

            "focus_area": question.get(
                "focus_area",
                question["category"]
            ),

            "score": score,

            "missing_topics": evaluation["missing_topics"],

            "improvements": evaluation["improvements"]
        })

    return sorted(

        priorities,

        key=lambda item: item["score"]
    )


# Generate local improvement recommendations
def generate_performance_recommendations(
    dimensions,
    evaluated_count,
    answered_count
):

    recommendations = []

    if evaluated_count == 0:

        return [

            "Evaluate at least one interview answer "
            "to receive performance insights."
        ]

    if evaluated_count < answered_count:

        recommendations.append(

            "Evaluate more submitted answers to "
            "obtain a more representative assessment."
        )

    for item in dimensions:

        if (
            item["score"] is not None
            and item["score"] < 7
        ):

            recommendations.append(
                DIMENSION_RECOMMENDATIONS[
                    item["dimension"]
                ]
            )

    if not recommendations:

        recommendations.append(

            "Continue practicing with different "
            "questions and more challenging examples."
        )

    return recommendations


# Build the complete performance report
def build_interview_performance(session):

    if session["status"] not in {
        "completed",
        "abandoned"
    }:

        raise ValueError(
            "Finish the interview before generating a report."
        )

    total_questions = len(session["questions"])

    answered = sum(

        item["status"] == "answered"

        for item in session["answers"]
    )

    skipped = sum(

        item["status"] == "skipped"

        for item in session["answers"]
    )

    evaluated_answers = get_evaluated_answers(
        session
    )

    evaluated = len(evaluated_answers)

    scores = [

        record["evaluation"]["overall_score"]

        for record in evaluated_answers
    ]

    dimensions = analyze_dimensions(
        evaluated_answers
    )

    categories = analyze_categories(
        session
    )

    strengths = sorted(

        [

            item

            for item in dimensions

            if item["score"] is not None

            and item["score"] >= 8
        ],

        key=lambda item: item["score"],

        reverse=True
    )

    development_areas = sorted(

        [

            item

            for item in dimensions

            if item["score"] is not None

            and item["score"] < 7
        ],

        key=lambda item: item["score"]
    )

    return {

        "version": PERFORMANCE_VERSION,

        "session_id": session["session_id"],

        "target_role": (
            session["configuration"]["target_role"]
        ),

        "interview_type": (
            session["configuration"]["interview_type"]
        ),

        "difficulty": (
            session["configuration"]["difficulty"]
        ),

        "status": session["status"],

        "total_questions": total_questions,

        "answered": answered,

        "skipped": skipped,

        "unattempted": (
            total_questions - answered - skipped
        ),

        "evaluated": evaluated,

        "average_score": calculate_average(scores),

        "highest_score": max(scores) if scores else None,

        "lowest_score": min(scores) if scores else None,

        "answer_rate": calculate_percentage(
            answered,
            total_questions
        ),

        "evaluation_coverage": calculate_percentage(
            evaluated,
            total_questions
        ),

        "dimensions": dimensions,

        "categories": categories,

        "strengths": strengths,

        "development_areas": development_areas,

        "learning_priorities": (
            identify_learning_priorities(session)
        ),

        "recommendations": (
            generate_performance_recommendations(
                dimensions,
                evaluated,
                answered
            )
        ),

        "disclaimer": (

            "Performance scores are based on "
            "AI-evaluated written answers and "
            "do not establish professional competence "
            "or predict hiring outcomes."
        )
    }