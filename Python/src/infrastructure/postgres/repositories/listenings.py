from uuid import UUID

from sqlalchemy import Engine, select

from src.domain.models.listening import Listening
from src.domain.models.track import TrackNotFound
from src.domain.models.user import UserNotFound
from src.infrastructure.postgres.tables import listenings, tracks, users


def add_listening(engine: Engine, user_id: UUID, track_id: UUID) -> Listening:
    user = (
        select(users.c.id)
        .where(users.c.id == user_id)
        .with_for_update(read=True, key_share=True)
    )
    track = (
        select(tracks.c.title)
        .where(tracks.c.id == track_id)
        .with_for_update(read=True, key_share=True)
    )
    query = (
        listenings.insert()
        .values(user_id=user_id, track_id=track_id)
        .returning(*listenings.c)
    )
    with engine.begin() as connection:
        #Не даём удалить пользователя и трек до сохранения события
        if connection.scalar(user) is None:
            raise UserNotFound("User not found")
        track_name = connection.scalar(track)
        if track_name is None:
            raise TrackNotFound("Track not found")
        row = connection.execute(query).one()
    return Listening(
        id=row.id,
        user_id=row.user_id,
        track_id=row.track_id,
        listened_at=row.listened_at,
        track_name=track_name,
    )


def get_listening_history(engine: Engine, user_id: UUID) -> list[Listening]:
    query = (
        select(*listenings.c, tracks.c.title.label("track_name"))
        .join(tracks, tracks.c.id == listenings.c.track_id)
        .where(listenings.c.user_id == user_id)
        .order_by(listenings.c.listened_at.desc(), listenings.c.id.desc())
    )
    with engine.connect() as connection:
        return [Listening(**row) for row in connection.execute(query).mappings()]
