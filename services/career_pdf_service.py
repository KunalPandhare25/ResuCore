from datetime import datetime

from services.report_export_service import (
    generate_pdf_report
)


# Format percentage values
def format_score(value):

    if value is None:

        return "Not available"

    return f"{float(value):g}%"


# Create a report metrics section
def create_metrics_section(
    heading,
    metrics
):

    if not metrics:

        return {

            "heading": heading,

            "paragraphs": [
                "No saved information available."
            ]
        }

    return {

        "heading": heading,

        "metrics": metrics
    }


# Build unified career report sections
def build_career_report_sections(report):

    sections = []

    # All-time activity
    sections.append(

        create_metrics_section(

            "All-time saved activity",

            list(
                report["all_time_activity"].items()
            )
        )
    )

    # Preparation milestones
    sections.append(

        create_metrics_section(

            "Preparation milestones",

            [

                (

                    item["title"],

                    "Recorded"
                    if item["recorded"]
                    else "Pending"
                )

                for item in report[
                    "preparation_milestones"
                ]
            ]
        )
    )

    # Activity during selected period
    activity = report["period_activity"]

    sections.append({

        "heading": "Activity during reporting period",

        "metrics": [

            (
                "Saved activity",
                activity["total_activity"]
            ),

            (
                "Active days",
                activity["active_days"]
            )
        ],

        "table": {

            "headers": [

                "Module",

                "Saved items",

                "Share"
            ],

            "rows": [

                [

                    item["activity_type"],

                    item["total"],

                    format_score(
                        item["percentage"]
                    )
                ]

                for item in activity["distribution"]
            ]
        }
    })

    # Resume intelligence
    resume = report.get("latest_resume")

    sections.append(

        create_metrics_section(

            "Resume intelligence",

            [

                (
                    "Recognized skills",
                    resume["skills_identified"]
                ),

                (
                    "Profile coverage",

                    format_score(
                        resume["profile_coverage"]
                    )
                )

            ] if resume else []
        )
    )

    # Latest job comparison
    job = report.get("latest_job_match")

    sections.append(

        create_metrics_section(

            "Latest job comparison",

            [

                (
                    "Job title",
                    job["job_title"]
                ),

                (
                    "Compatibility score",

                    format_score(
                        job["compatibility_score"]
                    )
                ),

                (
                    "Evaluation type",
                    job["evaluation_type"]
                )

            ] if job else []
        )
    )

    # Career development
    career = report.get(
        "latest_career_report"
    )

    sections.append(

        create_metrics_section(

            "Career development",

            [

                (
                    "Target role",
                    career["target_role"]
                ),

                (
                    "Report type",
                    career["report_type"]
                ),

                (
                    "Evaluation type",
                    career["evaluation_type"]
                )

            ] if career else []
        )
    )

    # Latest mock interview
    interview = report.get(
        "latest_interview"
    )

    sections.append(

        create_metrics_section(

            "Latest mock interview",

            [

                (
                    "Target role",
                    interview["target_role"]
                ),

                (
                    "Interview type",
                    interview["interview_type"]
                ),

                (
                    "Difficulty",
                    interview["difficulty"]
                ),

                (
                    "Status",
                    interview["status"]
                ),

                (

                    "Evaluated questions",

                    f'{interview["evaluated_count"]} / '
                    f'{interview["question_count"]}'
                ),

                (

                    "Average evaluated score",

                    format_score(
                        interview["average_evaluated_score"]
                    )
                )

            ] if interview else []
        )
    )

    # Interview progress
    groups = report["interview_progress"]

    if groups:

        rows = []

        for group in groups[:5]:

            change = group["overall_change"]

            rows.append([

                group["configuration"],

                group["total_attempts"],

                format_score(
                    group["latest_score"]
                ),

                format_score(
                    group["best_score"]
                ),

                (
                    f"{change:+g} pp"

                    if change is not None

                    else "N/A"
                )
            ])

        sections.append({

            "heading": "Interview performance trends",

            "table": {

                "headers": [

                    "Interview",

                    "Attempts",

                    "Latest",

                    "Best",

                    "Change"
                ],

                "rows": rows
            }
        })

        if len(groups) > 5:

            sections.append({

                "paragraphs": [

                    "Showing the five most recent "
                    "interview groups. Complete trends "
                    "are available in CSV and JSON exports."
                ]
            })

    else:

        sections.append({

            "heading": "Interview performance trends",

            "paragraphs": [

                "No fully evaluated comparable "
                "interviews are available for this period."
            ]
        })

    # Recommended career actions
    sections.append({

        "heading": "Recommended career actions",

        "bullets": [

            f'{item["title"]}: {item["description"]}'

            for item in report[
                "recommended_actions"
            ]
        ]
    })

    # Optional AI career insights
    insights = report.get("ai_insights")

    if insights:

        data = insights["data"]

        overview = []

        if insights.get("target_role"):

            overview.append(

                "Target role: "
                + insights["target_role"]
            )

        overview.append(
            data["overview"]
        )

        sections.append({

            "heading": "Personalized AI career insights",

            "paragraphs": overview
        })

        for item in data["priorities"]:

            sections.append({

                "heading": item["title"],

                "paragraphs": [
                    item["rationale"]
                ],

                "bullets": [

                    *item["steps"],

                    "Checkpoint: "
                    + item["checkpoint"]
                ]
            })

        if data["review_notes"]:

            sections.append({

                "heading": "AI review notes",

                "bullets": data["review_notes"]
            })

    # Report limitations
    sections.append({

        "heading": "Assessment limitations",

        "bullets": report["limitations"]
    })

    return sections


# Generate career PDF using the shared engine
def generate_career_pdf(report):

    period = report["reporting_period"]

    subtitle = (

        f'Reporting period: {period["start_date"]} '

        f'to {period["end_date"]} (UTC)'
    )

    generated_at = datetime.fromisoformat(
        report["generated_at"]
    )

    sections = build_career_report_sections(
        report
    )

    return generate_pdf_report(

        title=report["report_title"],

        subtitle=subtitle,

        sections=sections,

        generated_at=generated_at
    )