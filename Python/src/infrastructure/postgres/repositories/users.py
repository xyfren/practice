from uuid import UUID

from sqlalchemy import Engine, select
from sqlalchemy.dialects.postgresql import insert

from src.infrastructure.postgres.tables import users


def add_user(engine: Engine, username: str, password: str) -> UUID | None:
    query = (
        insert(users)
        .values(username=username, password=password)
        .on_conflict_do_nothing(constraint="uq_users_username")
        .returning(users.c.id)
    )
    with engine.begin() as connection:
        return connection.execute(query).scalar_one_or_none()


def get_user_credentials(
    engine: Engine, username: str
) -> tuple[UUID, str | None] | None:
    query = select(users.c.id, users.c.password).where(users.c.username == username)
    with engine.connect() as connection:
        row = connection.execute(query).one_or_none()
    if row is None:
        return None
    return row.id, row.password
