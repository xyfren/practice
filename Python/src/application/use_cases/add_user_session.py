from collections.abc import Callable
from uuid import UUID

from src.domain.credentials import normalize_password, normalize_username


class InvalidLogin(ValueError):
    pass


def add_user_session(
    username: str,
    password: str,
    get_user_credentials: Callable[[str], tuple[UUID, str | None] | None],
    add_session_in_repository: Callable[[UUID], str],
) -> str:
    try:
        username = normalize_username(username)
        password = normalize_password(password)
    except ValueError as exc:
        raise InvalidLogin("Invalid username or password") from exc

    credentials = get_user_credentials(username)
    if credentials is None or credentials[1] != password:
        raise InvalidLogin("Invalid username or password")

    return add_session_in_repository(credentials[0])
