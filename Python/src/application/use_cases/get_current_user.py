from collections.abc import Callable

from src.domain.models.user import User


class InvalidSession(LookupError):
    pass


def get_current_user(
    token: str | None, get_user_by_token: Callable[[str], User | None]
) -> User:
    if token is not None:
        user = get_user_by_token(token)
        if user is not None:
            return user
    raise InvalidSession("A valid session token is required")
