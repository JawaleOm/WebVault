"""Validation utilities."""

import re
from urllib.parse import urlparse

EMAIL_REGEX = re.compile(
    r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
    re.IGNORECASE,
)

PHONE_REGEX = re.compile(
    r"(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}"
    r"|(?:\+?[0-9]{1,4}[-.\s]?)?(?:\([0-9]{1,5}\)[-.\s]?)?[0-9](?:[-.\s]?[0-9]){6,14}",
    re.MULTILINE,
)


def validate_url(url: str) -> bool:
    """Validate that a URL is properly formatted and uses http/https."""
    try:
        result = urlparse(url)
        return all(
            [
                result.scheme in ("http", "https"),
                result.netloc,
                len(url) < 2048,
            ]
        )
    except Exception:
        return False


def validate_email(email: str) -> bool:
    """Validate email format."""
    return bool(EMAIL_REGEX.fullmatch(email))


def validate_password(password: str) -> tuple[bool, str]:
    """Validate password strength. Returns (is_valid, message)."""
    if len(password) < 8:
        return False, "Password must be at least 8 characters"
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter"
    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter"
    if not re.search(r"[0-9]", password):
        return False, "Password must contain at least one digit"
    return True, "Password is valid"


def extract_emails(text: str) -> list[str]:
    """Extract all email addresses from text."""
    return list(set(EMAIL_REGEX.findall(text)))


def extract_phones(text: str) -> list[str]:
    """Extract all phone numbers from text."""
    matches = PHONE_REGEX.findall(text)
    return list(set(m.strip() for m in matches if len(m.strip()) >= 7))
