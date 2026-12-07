from io import BytesIO

import pymupdf
from docx import Document

from utils.file_validator import validate_resume_file
from services.resume_service import extract_resume


# Test PDF validation
def test_valid_pdf():

    valid, message = validate_resume_file(
        "resume.pdf",
        1024
    )

    assert valid


# Test DOCX validation
def test_valid_docx():

    valid, message = validate_resume_file(
        "resume.docx",
        1024
    )

    assert valid


# Test unsupported format
def test_invalid_extension():

    valid, message = validate_resume_file(
        "resume.png",
        1024
    )

    assert not valid


# Test empty document
def test_empty_file():

    valid, message = validate_resume_file(
        "resume.pdf",
        0
    )

    assert not valid


# Test oversized file
def test_large_file():

    valid, message = validate_resume_file(
        "resume.pdf",
        11 * 1024 * 1024
    )

    assert not valid


# Test uppercase extension
def test_uppercase_extension():

    valid, message = validate_resume_file(
        "resume.PDF",
        1024
    )

    assert valid


# Test actual PDF extraction
def test_pdf_extraction():

    with pymupdf.open() as document:

        page = document.new_page()

        page.insert_text(
            (72, 72),
            "Python Developer Resume"
        )

        file_bytes = document.tobytes()

    result = extract_resume(
        "resume.pdf",
        file_bytes
    )

    assert result["success"]
    assert result["page_count"] == 1
    assert "Python Developer" in result["raw_text"]


# Test actual DOCX extraction
def test_docx_extraction():

    document = Document()

    document.add_paragraph(
        "Python Developer Resume"
    )

    buffer = BytesIO()

    document.save(buffer)

    result = extract_resume(
        "resume.docx",
        buffer.getvalue()
    )

    assert result["success"]
    assert "Python Developer" in result["raw_text"]


# Test DOCX table extraction
def test_docx_table_extraction():

    document = Document()

    table = document.add_table(
        rows=1,
        cols=2
    )

    table.cell(0, 0).text = "Skills"
    table.cell(0, 1).text = "Python"

    buffer = BytesIO()

    document.save(buffer)

    result = extract_resume(
        "resume.docx",
        buffer.getvalue()
    )

    assert result["success"]
    assert "Python" in result["raw_text"]


# Test corrupted document
def test_corrupted_pdf():

    result = extract_resume(
        "resume.pdf",
        b"invalid document content"
    )

    assert not result["success"]


# Test blank PDF
def test_blank_pdf():

    with pymupdf.open() as document:

        document.new_page()

        file_bytes = document.tobytes()

    result = extract_resume(
        "resume.pdf",
        file_bytes
    )

    assert not result["success"]