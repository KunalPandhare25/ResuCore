"""Tests for the shared ResuCore PDF engine."""

import unittest

from datetime import datetime, timezone

from services.report_export_service import generate_pdf_report


class ReportExportTests(unittest.TestCase):

    def test_pdf_generation(self):

        result = generate_pdf_report(
            title="Resume Analysis",
            subtitle="Sample report",
            sections=[
                {
                    "heading": "Overview",
                    "metrics": [("ATS score", "81/100")],
                    "paragraphs": ["A clear professional summary."],
                    "bullets": ["Python", "SQL"],
                },
            ],
            generated_at=datetime(2026, 12, 17, tzinfo=timezone.utc),
        )

        self.assertIsInstance(result, bytes)
        self.assertTrue(result.startswith(b"%PDF-"))
        self.assertIn(b"%%EOF", result[-100:])

    def test_markup_is_rendered_as_literal_text(self):

        result = generate_pdf_report(
            title="Report",
            sections=[
                {
                    "paragraphs": [
                        'C++ & Python <script> "example" \n next line',
                        None,
                        0,
                        False,
                    ],
                },
            ],
        )

        self.assertTrue(result.startswith(b"%PDF-"))

    def test_long_document(self):

        result = generate_pdf_report(
            title="Learning Roadmap",
            sections=[
                {
                    "heading": f"Week {week}",
                    "paragraphs": ["Practice building REST APIs. " * 60],
                    "table": {
                        "headers": ["Task", "Checkpoint"],
                        "rows": [
                            ["Build a project", "Complete tests"],
                            ["Review code", "Record progress"],
                        ],
                    },
                }
                for week in range(1, 13)
            ],
        )

        self.assertTrue(result.startswith(b"%PDF-"))

    def test_invalid_title(self):

        with self.assertRaises(ValueError):
            generate_pdf_report("", [{"paragraphs": ["Sample"]}])

    def test_empty_sections(self):

        with self.assertRaises(ValueError):
            generate_pdf_report("Report", [])

    def test_invalid_table_row(self):

        with self.assertRaises(ValueError):
            generate_pdf_report(
                "Report",
                [
                    {
                        "table": {
                            "headers": ["Metric", "Value"],
                            "rows": [["Only one column"]],
                        },
                    }
                ],
            )

    def test_invalid_paragraphs(self):

        with self.assertRaises(ValueError):
            generate_pdf_report(
                "Report",
                [{"paragraphs": "Use a list instead"}],
            )

    def test_timezone_required(self):

        with self.assertRaises(ValueError):
            generate_pdf_report(
                "Report",
                [{"paragraphs": ["Sample"]}],
                generated_at=datetime(2026, 12, 17),
            )


if __name__ == "__main__":
    unittest.main()