from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import Engine, select

from src.domain.models.track import Track
from src.infrastructure.postgres.tables import tracks


@contextmanager
def add_track(engine: Engine, track: Track) -> Iterator[None]:
    with engine.begin() as connection:
        connection.execute(
            tracks.insert().values(
                id=track.id,
                title=track.title,
                original_filename=track.original_filename,
                artist_id=track.artist_id,
            )
        )
        yield


def get_tracks(engine: Engine) -> list[Track]:
    columns = tracks.c
    query = select(
        columns.id, columns.title, columns.original_filename, columns.artist_id
    )
    with engine.connect() as connection:
        rows = connection.execute(query.order_by(columns.id)).mappings()
        return [Track(**row) for row in rows]
