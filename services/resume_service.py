from io import BytesIO
from pathlib import Path

import pymupdf
from docx import Document

from utils.file_validator import validate_resume_file


# Extract text from PDF
def extract_pdf_text(file_bytes):

    pages = []

    with pymupdf.open(
        stream=file_bytes,
        filetype="pdf"
    ) as document:

        if not document.is_pdf:
            raise ValueError("Invalid PDF document.")

        if document.needs_pass:
            raise ValueError(
                "Password-protected PDFs are not supported."
            )

        for page in document:

            page_text = page.get_text(
                "text",
                sort=True
            )

            pages.append(page_text)

        page_count = len(document)

    return "\n".join(pages), page_count


# Extract text from DOCX
def extract_docx_text(file_bytes):

    document = Document(BytesIO(file_bytes))

    text_parts = []

    # Extract paragraphs
    for paragraph in document.paragraphs:

        if paragraph.text.strip():
            text_parts.append(paragraph.text)

    # Extract table content
    for table in document.tables:

        for row in table.rows:

            row_text = []

            for cell in row.cells:

                if cell.text.strip():
                    row_text.append(cell.text)

            if row_text:
                text_parts.append(
                    " | ".join(row_text)
                )

    return "\n".join(text_parts)


# Process uploaded resume
def extract_resume(filename, file_bytes):

    valid, message = validate_resume_file(
        filename,
        len(file_bytes)
    )

    if not valid:
        return {
            "success": False,
            "message": message
        }

    extension = Path(filename).suffix.lower()

    try:

        page_count = None

        if extension == ".pdf":

            text, page_count = extract_pdf_text(
                file_bytes
            )

        elif extension == ".docx":

            text = extract_docx_text(file_bytes)

        else:

            return {
                "success": False,
                "message": "Unsupported file format."
            }

        text = text.strip()

        if not text:

            return {
                "success": False,
                "message": (
                    "No readable text was found. "
                    "Please upload a text-based resume."
                )
            }

        return {
            "success": True,
            "message": "Resume extracted successfully.",
            "filename": filename,
            "file_type": extension[1:].upper(),
            "file_size": len(file_bytes),
            "page_count": page_count,
            "character_count": len(text),
            "word_count": len(text.split()),
            "raw_text": text
        }

    except ValueError as error:

        return {
            "success": False,
            "message": str(error)
        }

    except Exception:

        return {
            "success": False,
            "message": (
                "Unable to read the document. "
                "Please upload a valid PDF or DOCX file."
            )
        }