import pytest
import pymupdf

from services.career_pdf_service import (

    build_career_report_sections,

    generate_career_pdf
)


@pytest.fixture
def report():

    return {

        "report_title": (
            "ResuCore Career Intelligence Report"
        ),

        "generated_at": (
            "2026-12-17T10:00:00+00:00"
        ),

        "reporting_period": {

            "start_date": "2026-12-01",

            "end_date": "2026-12-17",

            "timezone": "UTC"
        },

        "all_time_activity": {

            "Saved resume analyses": 2,

            "Saved mock interviews": 3
        },

        "latest_resume": {

            "skills_identified": 15,

            "profile_coverage": 80
        },

        "latest_job_match": None,

        "latest_career_report": None,

        "latest_interview": None,

        "preparation_milestones": [

            {

                "title": "Resume preparation",

                "recorded": True
            }
        ],

        "period_activity": {

            "total_activity": 2,

            "active_days": 1,

            "distribution": [

                {

                    "activity_type": "Resume analyses",

                    "total": 2,

                    "percentage": 100
                }
            ],

            "daily_activity": []
        },

        "interview_progress": [],

        "recommended_actions": [

            {

                "title": "Practice interview",

                "description": (
                    "Complete another practice interview."
                )
            }
        ],

        "ai_insights": None,

        "limitations": [

            "Scores are practice estimates."
        ]
    }


def extract_pdf_text(data):

    with pymupdf.open(

        stream=data,

        filetype="pdf"

    ) as document:

        return "\n".join(

            page.get_text()

            for page in document
        )


def test_report_sections(report):

    sections = build_career_report_sections(report)

    assert isinstance(sections, list)

    headings = [

        item.get("heading")

        for item in sections
    ]

    assert "Resume intelligence" in headings

    assert "Assessment limitations" in headings


def test_pdf_generation(report):

    result = generate_career_pdf(report)

    assert isinstance(result, bytes)

    assert result.startswith(b"%PDF")


def test_pdf_readable(report):

    result = generate_career_pdf(report)

    with pymupdf.open(

        stream=result,

        filetype="pdf"

    ) as document:

        assert len(document) > 0


def test_pdf_contains_title(report):

    result = generate_career_pdf(report)

    content = extract_pdf_text(result)

    normalized_content = " ".join(content.split())

    assert report["report_title"] in normalized_content


def test_pdf_contains_report_data(report):

    result = generate_career_pdf(report)

    content = extract_pdf_text(result)

    assert "Resume intelligence" in content

    assert "Practice interview" in content

    assert "Assessment limitations" in content


def test_pdf_handles_missing_data(report):

    report["latest_resume"] = None

    result = generate_career_pdf(report)

    assert result.startswith(b"%PDF")


def test_pdf_escapes_special_characters(report):

    report["recommended_actions"][0]["title"] = (

        "Research & Development <AI>"
    )

    result = generate_career_pdf(report)

    content = extract_pdf_text(result)

    assert "Research & Development <AI>" in content