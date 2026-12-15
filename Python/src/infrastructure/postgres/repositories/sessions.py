from datetime import timedelta
from hashlib import sha256
from secrets import token_urlsafe
from uuid import UUID

from sqlalchemy import Engine, func, select

from src.domain.models.user import User
from src.infrastructure.postgres.tables import user_sessions, users

SESSION_TTL_SECONDS = 24 * 60 * 60


def _token_hash(token: str) -> bytes:
    return sha256(token.encode("utf-8")).digest()


def add_user_session(engine: Engine, user_id: UUID) -> str:
    token = token_urlsafe(32)
    query = user_sessions.insert().values(
        token_hash=_token_hash(token),
        user_id=user_id,
        expires_at=func.now() + timedelta(seconds=SESSION_TTL_SECONDS),
    )
    with engine.begin() as connection:
        connection.execute(query)
    return token


def get_current_user(engine: Engine, token: str) -> User | None:
    query = (
        select(users.c.id, users.c.username)
        .join(user_sessions, user_sessions.c.user_id == users.c.id)
        .where(
            user_sessions.c.token_hash == _token_hash(token),
            user_sessions.c.expires_at > func.now(),
        )
    )
    with engine.connect() as connection:
        row = connection.execute(query).one_or_none()
    if row is None:
        return None
    return User(id=row.id, username=row.username)
