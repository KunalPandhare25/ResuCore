from pathlib import Path


# Allowed resume formats
ALLOWED_EXTENSIONS = {".pdf", ".docx"}

MAX_FILE_SIZE = 10 * 1024 * 1024


# Validate uploaded resume
def validate_resume_file(filename, file_size):

    if not filename:
        return False, "Please select a resume."

    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        return False, "Only PDF and DOCX files are supported."

    if file_size <= 0:
        return False, "The uploaded file is empty."

    if file_size > MAX_FILE_SIZE:
        return False, "Resume size must not exceed 10 MB."

    return True, "File validation successful."