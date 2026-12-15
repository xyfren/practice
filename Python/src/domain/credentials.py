import re
from unicodedata import normalize


def normalize_username(username: str) -> str:
    username = username.strip()
    if re.fullmatch(r"[a-zA-Z0-9_]{3,32}", username) is None:
        raise ValueError("Use 3 to 32 letters (A-Z), digits, or underscores")
    return username.lower()


def normalize_password(password: str) -> str:
    password = normalize("NFC", password)
    if not 15 <= len(password) <= 128:
        raise ValueError("Use a password of 15 to 128 characters")
    if "\0" in password:
        raise ValueError("Use valid Unicode characters in the password")
    try:
        password.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError("Use valid Unicode characters in the password") from exc
    return password
