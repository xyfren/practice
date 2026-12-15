from dataclasses import dataclass
from uuid import UUID


class UserNotFound(LookupError):
    pass


@dataclass(frozen=True)
class User:
    id: UUID
    username: str
