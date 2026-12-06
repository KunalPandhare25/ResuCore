import bcrypt
import mysql.connector

from database.repository import (
    get_user_by_email,
    create_user
)

from utils.validators import (
    validate_name,
    validate_email,
    validate_password
)


# Hash password
def hash_password(password):
    password_bytes = password.encode("utf-8")

    hashed = bcrypt.hashpw(
        password_bytes,
        bcrypt.gensalt()
    )

    return hashed.decode("utf-8")


# Verify password
def verify_password(password, password_hash):
    try:
        password_bytes = password.encode("utf-8")

        if len(password_bytes) > 72:
            return False

        return bcrypt.checkpw(
            password_bytes,
            password_hash.encode("utf-8")
        )

    except (ValueError, TypeError):
        return False


# Register user
def register_user(full_name, email, password, confirm_password):
    full_name = full_name.strip()
    email = email.strip().lower()

    if not validate_name(full_name):
        return False, "Please enter a valid full name."

    if not validate_email(email):
        return False, "Please enter a valid email address."

    valid, message = validate_password(password)

    if not valid:
        return False, message

    if password != confirm_password:
        return False, "Passwords do not match."

    try:
        password_hash = hash_password(password)

        create_user(
            full_name,
            email,
            password_hash
        )

        return True, "Account created successfully."

    except mysql.connector.IntegrityError as error:
        if error.errno == 1062:
            return False, "Unable to register with this email."

        return False, "Registration failed. Please try again."

    except mysql.connector.Error:
        return False, "Database unavailable. Please try again."


# Authenticate user
def login_user(email, password):
    email = email.strip().lower()

    if not validate_email(email) or not password:
        return False, "Invalid email or password.", None

    try:
        user = get_user_by_email(email)

        if not user:
            return False, "Invalid email or password.", None

        if not verify_password(password, user["password_hash"]):
            return False, "Invalid email or password.", None

        authenticated_user = {
            "user_id": user["user_id"],
            "full_name": user["full_name"],
            "email": user["email"]
        }

        return True, "Login successful.", authenticated_user

    except mysql.connector.Error:
        return False, "Database unavailable. Please try again.", None