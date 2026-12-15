from collections.abc import Callable
from uuid import UUID

from src.domain.credentials import normalize_password, normalize_username
from src.domain.models.user import User


class InvalidRegistration(ValueError):
    pass


class UsernameTaken(Exception):
    pass


def add_user(
    username: str,
    password: str,
    add_user_in_repository: Callable[[str, str], UUID | None],
) -> User:
    try:
        username = normalize_username(username)
        password = normalize_password(password)
    except ValueError as exc:
        raise InvalidRegistration(str(exc)) from exc

    user_id = add_user_in_repository(username, password)
    if user_id is None:
        raise UsernameTaken("Username already taken")
    return User(id=user_id, username=username)
