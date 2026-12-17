"""Shared, in-memory PDF report engine for ResuCore."""

from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from threading import RLock
from xml.sax.saxutils import escape

import re
import reportlab

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    CondPageBreak,
    LongTable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    TableStyle,
)


# Print-friendly ResuCore palette
BRAND = colors.HexColor("#192C27")
GREEN = colors.HexColor("#477460")
MUTED = colors.HexColor("#576960")
BORDER = colors.HexColor("#DCE4DF")
SOFT = colors.HexColor("#F0F5F0")
WHITE = colors.white

FONT = "ResuCoreRegular"
FONT_BOLD = "ResuCoreBold"
MARGIN = 18 * mm
PAGE_WIDTH, PAGE_HEIGHT = A4
# Account for the default six-point frame padding on each side.
CONTENT_WIDTH = PAGE_WIDTH - 2 * MARGIN - 12

# Serialize report builds using the shared embedded fonts.
_PDF_LOCK = RLock()


# Use fonts bundled with ReportLab, not OS-specific font paths.
def _register_fonts():

    font_dir = Path(reportlab.__file__).resolve().parent / "fonts"

    if FONT not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(
            TTFont(FONT, str(font_dir / "Vera.ttf"))
        )

    if FONT_BOLD not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(
            TTFont(FONT_BOLD, str(font_dir / "VeraBd.ttf"))
        )


# Escape user content before passing it to ReportLab Paragraph.
def _safe_text(value):

    if value is None:
        value = "Not available"

    if isinstance(value, bool):
        value = "Yes" if value else "No"

    text = str(value)

    # Remove invalid XML control characters.
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff]", "", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    return escape(text).replace("\n", "<br/>")


# Build reusable document typography.
def _create_styles():

    base = ParagraphStyle(
        "ResuCoreBody",
        fontName=FONT,
        fontSize=10,
        leading=15,
        textColor=BRAND,
        alignment=TA_LEFT,
        spaceAfter=7,
        splitLongWords=1,
    )

    return {
        "body": base,
        "title": ParagraphStyle(
            "ResuCoreTitle",
            parent=base,
            fontName=FONT_BOLD,
            fontSize=25,
            leading=31,
            spaceAfter=8,
        ),
        "subtitle": ParagraphStyle(
            "ResuCoreSubtitle",
            parent=base,
            fontSize=11,
            leading=17,
            textColor=MUTED,
            spaceAfter=16,
        ),
        "heading": ParagraphStyle(
            "ResuCoreHeading",
            parent=base,
            fontName=FONT_BOLD,
            fontSize=14,
            leading=19,
            textColor=GREEN,
            spaceBefore=13,
            spaceAfter=8,
            keepWithNext=0,
        ),
        "bullet": ParagraphStyle(
            "ResuCoreBullet",
            parent=base,
            leftIndent=13,
            firstLineIndent=0,
            bulletIndent=2,
            bulletFontName=FONT,
            bulletFontSize=9,
        ),
        "cell": ParagraphStyle(
            "ResuCoreCell",
            parent=base,
            fontSize=9,
            leading=13,
            spaceAfter=0,
        ),
        "header_cell": ParagraphStyle(
            "ResuCoreHeaderCell",
            parent=base,
            fontName=FONT_BOLD,
            fontSize=9,
            leading=13,
            textColor=WHITE,
            spaceAfter=0,
        ),
    }


def _paragraph(value, style):

    return Paragraph(_safe_text(value), style)


# Build a page-splitting table with a repeated header.
def _report_table(headers, rows, styles):

    if not isinstance(headers, (list, tuple)) or not headers:
        raise ValueError("Table headers must be a non-empty list.")

    if not isinstance(rows, (list, tuple)):
        raise ValueError("Table rows must be a list.")

    count = len(headers)

    data = [
        [_paragraph(value, styles["header_cell"]) for value in headers]
    ]

    for row in rows:

        if not isinstance(row, (list, tuple)) or len(row) != count:
            raise ValueError("Each table row must match the header count.")

        data.append(
            [_paragraph(value, styles["cell"]) for value in row]
        )

    # Give the description/value more room in a two-column table.
    if count == 2:
        widths = [CONTENT_WIDTH * 0.33, CONTENT_WIDTH * 0.67]
    else:
        widths = [CONTENT_WIDTH / count] * count

    table = LongTable(
        data,
        colWidths=widths,
        repeatRows=1,
        splitByRow=1,
        splitInRow=1,
        hAlign="LEFT",
    )

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), BRAND),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [SOFT, WHITE]),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 9),
            ("RIGHTPADDING", (0, 0), (-1, -1), 9),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("LINEBELOW", (0, 0), (-1, -1), 0.4, BORDER),
        ])
    )

    return table


def _draw_page(canvas, doc, date_label):

    canvas.saveState()

    # Brand header
    canvas.setFillColor(BRAND)
    canvas.rect(0, PAGE_HEIGHT - 19 * mm, PAGE_WIDTH, 19 * mm, fill=1, stroke=0)

    canvas.setFont(FONT_BOLD, 15)
    canvas.setFillColor(WHITE)
    canvas.drawString(MARGIN, PAGE_HEIGHT - 12 * mm, "resucore.")

    canvas.setFont(FONT, 8)
    canvas.setFillColor(colors.HexColor("#D8FFAB"))
    canvas.drawRightString(
        PAGE_WIDTH - MARGIN,
        PAGE_HEIGHT - 12 * mm,
        "CAREER INTELLIGENCE",
    )

    # Footer and page number
    canvas.setStrokeColor(BORDER)
    canvas.line(MARGIN, 20 * mm, PAGE_WIDTH - MARGIN, 20 * mm)

    canvas.setFillColor(MUTED)
    canvas.setFont(FONT, 8)
    canvas.drawString(MARGIN, 14 * mm, f"Generated {date_label}")
    canvas.drawRightString(
        PAGE_WIDTH - MARGIN,
        14 * mm,
        f"Page {doc.page}",
    )

    canvas.restoreState()


# Public PDF export function
def generate_pdf_report(title, sections, subtitle=None, generated_at=None):
    """
    Return a PDF as bytes, without writing a temporary file.

    Each section is a dictionary with an optional heading and one or more:
        paragraphs: list of text values
        bullets: list of text values
        metrics: list of (label, value) pairs
        table: {"headers": [...], "rows": [[...], ...]}

    Module-specific adapters should prepare the sections. Do not pass a
    raw internal result object directly to this function.
    """

    if not isinstance(title, str) or not title.strip():
        raise ValueError("A report title is required.")

    if not isinstance(sections, (list, tuple)) or not sections:
        raise ValueError("At least one report section is required.")

    generated_at = generated_at or datetime.now(timezone.utc)

    if not isinstance(generated_at, datetime):
        raise ValueError("generated_at must be a datetime.")

    if generated_at.tzinfo is None or generated_at.utcoffset() is None:
        raise ValueError("generated_at must include a timezone.")

    date_label = generated_at.astimezone(timezone.utc).strftime(
        "%d %b %Y, %H:%M UTC"
    )

    with _PDF_LOCK:

        _register_fonts()

        styles = _create_styles()
        story = [_paragraph(title, styles["title"])]

        if subtitle:
            story.append(_paragraph(subtitle, styles["subtitle"]))

        for section in sections:

            if not isinstance(section, dict):
                raise ValueError("Each section must be a dictionary.")

            if section.get("heading"):
                story.append(CondPageBreak(70))
                story.append(_paragraph(section["heading"], styles["heading"]))

            for field in ("paragraphs", "bullets", "metrics"):

                values = section.get(field, [])

                if not isinstance(values, (list, tuple)):
                    raise ValueError(f"{field} must be a list.")

            for item in section.get("paragraphs", []):
                story.append(_paragraph(item, styles["body"]))

            for item in section.get("bullets", []):
                story.append(
                    Paragraph(
                        _safe_text(item),
                        styles["bullet"],
                        bulletText="\u2022",
                    )
                )

            metrics = section.get("metrics", [])

            if metrics:
                story.append(_report_table(
                    ["Metric", "Value"], metrics, styles
                ))
                story.append(Spacer(1, 8))

            table = section.get("table")

            if table is not None:

                if not isinstance(table, dict):
                    raise ValueError("table must be a dictionary.")

                story.append(
                    _report_table(
                        table.get("headers"),
                        table.get("rows", []),
                        styles,
                    )
                )

                story.append(Spacer(1, 8))

        with BytesIO() as output:

            doc = SimpleDocTemplate(
                output,
                pagesize=A4,
                title=title,
                author="ResuCore",
                leftMargin=MARGIN,
                rightMargin=MARGIN,
                topMargin=28 * mm,
                bottomMargin=26 * mm,
                allowSplitting=1,
            )

            def draw_page(canvas, document):
                _draw_page(canvas, document, date_label)

            doc.build(
                story,
                onFirstPage=draw_page,
                onLaterPages=draw_page,
            )

            return output.getvalue()
