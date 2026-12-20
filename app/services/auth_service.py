"""Authentication and user account service backed by MySQL."""

import re
from typing import Optional

from werkzeug.security import check_password_hash, generate_password_hash

from app.db import DatabaseManager
from app.models import User

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class AuthError(Exception):
    """User-facing authentication or registration error."""


class DuplicateEmailError(AuthError):
    """Raised when attempting to register with an email already in use."""


class AuthService:
    """Handles student registration, credential verification, and user lookup."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    @staticmethod
    def validate_registration(
        full_name: str, email: str, password: str, confirm_password: str
    ) -> list[str]:
        """Return a list of validation error messages (empty when valid)."""
        errors: list[str] = []
        clean_name = full_name.strip()
        clean_email = email.strip().lower()

        if len(clean_name) < 2 or len(clean_name) > 100:
            errors.append("Full name must be between 2 and 100 characters.")
        if not EMAIL_RE.match(clean_email) or len(clean_email) > 150:
            errors.append("Please enter a valid email address.")
        if len(password) < 8:
            errors.append("Password must be at least 8 characters long.")
        if password != confirm_password:
            errors.append("Passwords do not match.")
        return errors

    def register_user(self, full_name: str, email: str, password: str) -> User:
        """Hash password and insert a new student user into MySQL."""
        clean_name = full_name.strip()
        clean_email = email.strip().lower()

        existing = self.db.fetch_one(
            "SELECT id FROM users WHERE email = %s",
            (clean_email,),
        )
        if existing:
            raise DuplicateEmailError("An account with this email already exists.")

        password_hash = generate_password_hash(password)
        user_id = self.db.execute(
            """
            INSERT INTO users (full_name, email, password_hash, role)
            VALUES (%s, %s, %s, 'student')
            """,
            (clean_name, clean_email, password_hash),
        )
        return User(
            id=user_id,
            full_name=clean_name,
            email=clean_email,
            role="student",
        )

    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """Verify email and password against stored hash. Return User or None."""
        clean_email = email.strip().lower()
        row = self.db.fetch_one(
            """
            SELECT id, full_name, email, password_hash, role, education_level
            FROM users
            WHERE email = %s
            """,
            (clean_email,),
        )
        if not row:
            return None
        if not check_password_hash(row["password_hash"], password):
            return None
        return User(
            id=row["id"],
            full_name=row["full_name"],
            email=row["email"],
            role=row["role"],
            education_level=row.get("education_level"),
        )

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        row = self.db.fetch_one(
            """
            SELECT id, full_name, email, role, education_level
            FROM users
            WHERE id = %s
            """,
            (user_id,),
        )
        if not row:
            return None
        return User(
            id=row["id"],
            full_name=row["full_name"],
            email=row["email"],
            role=row["role"],
            education_level=row.get("education_level"),
        )
