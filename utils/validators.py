import re


def validate_name(full_name):
    full_name = full_name.strip()
    return 2 <= len(full_name) <= 100


def validate_email(email):
    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    return (
        len(email) <= 255
        and bool(re.fullmatch(pattern, email))
    )

# Validate password requirements
def validate_password(password):

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    if len(password.encode("utf-8")) > 72:
        return False, "Password must not exceed 72 bytes."

    if not re.search(r"[A-Z]", password):
        return False, "Password must contain an uppercase letter."

    if not re.search(r"[a-z]", password):
        return False, "Password must contain a lowercase letter."

    if not re.search(r"[0-9]", password):
        return False, "Password must contain a number."

    if not re.search(r"[^A-Za-z0-9\s]", password):
        return False, "Password must contain a special character."

    return True, "Valid password."