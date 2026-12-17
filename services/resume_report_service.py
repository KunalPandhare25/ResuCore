"""Prepare Resume Analyzer data for the shared PDF export engine."""

from collections.abc import Mapping


def _label(field):

    labels = {
        "ats_score": "ATS score",
        "ats_analysis": "ATS analysis",
        "total_skills": "Total skills",
        "linkedin": "LinkedIn",
        "github": "GitHub",
        "nlp": "NLP",
    }

    key = str(field)
    return labels.get(key, key.replace("_", " ").title())


def _display(value):

    if value is None:
        return "Not available"

    if isinstance(value, bool):
        return "Yes" if value else "No"

    if value == "":
        return "Not provided"

    return str(value)


# Format nested report values without Python dict/list syntax.
def _readable_lines(value, prefix=""):

    if isinstance(value, Mapping):

        if not value:
            return [f"{prefix}: Not available" if prefix else "Not available"]

        lines = []

        for key, detail in value.items():

            label = _label(key)
            path = f"{prefix} / {label}" if prefix else label
            lines.extend(_readable_lines(detail, path))

        return lines

    if isinstance(value, (list, tuple)):

        if not value:
            return [f"{prefix}: Not detected" if prefix else "Not detected"]

        if all(not isinstance(item, (Mapping, list, tuple)) for item in value):

            text = ", ".join(_display(item) for item in value)
            return [f"{prefix}: {text}" if prefix else text]

        lines = []

        for number, item in enumerate(value, start=1):

            label = f"{prefix} {number}" if prefix else f"Item {number}"
            lines.extend(_readable_lines(item, label))

        return lines

    text = _display(value)
    return [f"{prefix}: {text}" if prefix else text]


def _append_group(sections, heading, value):

    if isinstance(value, Mapping):

        nested_sections = []

        for key, item in value.items():

            if key in {"success"}:
                continue

            if isinstance(item, (Mapping, list, tuple)):

                nested_sections.append({
                    "heading": f"{heading} — {_label(key)}",
                    "paragraphs": _readable_lines(item),
                })

        metrics = [
            (_label(key), _display(item))
            for key, item in value.items()
            if key not in {"success"}
            and not isinstance(item, (Mapping, list, tuple))
            and not (isinstance(item, str) and len(item) > 100)
        ]

        paragraphs = [
            f"{_label(key)}: {item}"
            for key, item in value.items()
            if key != "success"
            and isinstance(item, str)
            and len(item) > 100
        ]

        if metrics or paragraphs:
            sections.append({
                "heading": heading,
                "metrics": metrics,
                "paragraphs": paragraphs,
            })

        sections.extend(nested_sections)

        if not metrics and not paragraphs and not nested_sections:
            sections.append({
                "heading": heading,
                "paragraphs": ["No additional information available."],
            })

        return

    sections.append({
        "heading": heading,
        "paragraphs": _readable_lines(value),
    })


def build_resume_report_sections(report):
    """Create PDF sections from the existing resume intelligence result.

    The report is read-only. Full extracted text and the original JSON
    remain available through the advanced export.
    """

    if not isinstance(report, Mapping):
        raise ValueError("A resume intelligence result is required.")

    technical = report.get("technical_skills") or []
    soft = report.get("soft_skills") or []

    ats = report.get("ats_analysis")

    metrics = [
        ("Total skills", report.get("total_skills")),
        ("Technical skills", len(technical)),
        ("Soft skills", len(soft)),
        ("Sections detected", report.get("total_sections")),
    ]

    if isinstance(ats, Mapping) and ats.get("success"):

        for field in ("ats_score", "score", "overall_score"):
            if field in ats and ats[field] is not None:
                metrics.append(("ATS score", ats[field]))
                break

    sections = [{
        "heading": "Resume overview",
        "metrics": metrics,
        "paragraphs": [
            "Detected skills and ATS estimates reflect the available "
            "resume information and are not hiring guarantees."
        ],
    }]

    profile = report.get("professional_profile")

    if profile:
        _append_group(sections, "Professional profile", profile)
    else:
        sections.append({
            "heading": "Professional profile",
            "paragraphs": ["Professional profile not available."],
        })

    contacts = report.get("contacts")

    if isinstance(contacts, Mapping):

        rows = []

        for field, values in contacts.items():
            rows.append((_label(field), "\n".join(_readable_lines(values))))

        if rows:
            sections.append({
                "heading": "Detected contact information",
                "table": {
                    "headers": ["Contact field", "Detected information"],
                    "rows": rows,
                },
            })

    skill_rows = [
        ["Technical skills", ", ".join(_display(skill) for skill in technical) or "Not detected"],
        ["Soft skills", ", ".join(_display(skill) for skill in soft) or "Not detected"],
    ]

    categories = report.get("categorized_skills")

    if isinstance(categories, Mapping):
        skill_rows.extend(
            [_label(category), "\n".join(_readable_lines(values))]
            for category, values in categories.items()
        )

    sections.append({
        "heading": "Skill intelligence",
        "table": {
            "headers": ["Category", "Recognized skills"],
            "rows": skill_rows,
        },
    })

    if isinstance(ats, Mapping):

        if ats.get("success"):
            _append_group(sections, "ATS compatibility analysis", ats)
        else:
            sections.append({
                "heading": "ATS compatibility analysis",
                "paragraphs": [
                    _display(ats.get("message") or "ATS analysis not available.")
                ],
            })

    else:

        sections.append({
            "heading": "ATS compatibility analysis",
            "paragraphs": ["ATS analysis not available."],
        })

    detected = report.get("sections")

    if isinstance(detected, Mapping):

        labels = [_label(name) for name in detected if name != "header"]

        sections.append({
            "heading": "Detected resume sections",
            "bullets": labels or ["No standard section headings detected."],
        })

    stats = report.get("statistics")

    if isinstance(stats, Mapping) and stats:
        sections.append({
            "heading": "Text processing statistics",
            "metrics": [
                (_label(key), _display(value))
                for key, value in stats.items()
                if not isinstance(value, (Mapping, list, tuple))
            ],
        })

    return sections
