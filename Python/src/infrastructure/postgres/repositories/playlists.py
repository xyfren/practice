from uuid import UUID

from sqlalchemy import Engine, func, select
from sqlalchemy.dialects.postgresql import insert

from src.domain.models.playlist import (
    Playlist,
    PlaylistContents,
    PlaylistNotFound,
    PlaylistTrack,
    TrackAlreadyInPlaylist,
)
from src.domain.models.track import TrackNotFound
from src.infrastructure.postgres.tables import playlist_tracks, playlists, tracks


def add_playlist(engine: Engine, name: str, owner_id: UUID) -> UUID:
    query = (
        playlists.insert()
        .values(name=name, owner_id=owner_id)
        .returning(playlists.c.id)
    )
    with engine.begin() as connection:
        return connection.execute(query).scalar_one()


def get_playlists(engine: Engine, owner_id: UUID) -> list[Playlist]:
    query = (
        select(playlists.c.id, playlists.c.name, playlists.c.owner_id)
        .where(playlists.c.owner_id == owner_id)
        .order_by(playlists.c.name, playlists.c.id)
    )
    with engine.connect() as connection:
        return [
            Playlist(id=row.id, name=row.name, owner_id=row.owner_id)
            for row in connection.execute(query)
        ]


def get_playlist(engine: Engine, playlist_id: UUID, owner_id: UUID) -> PlaylistContents:
    query = (
        select(
            playlists.c.id,
            playlists.c.name,
            playlists.c.owner_id,
            playlist_tracks.c.track_id,
            playlist_tracks.c.position,
            tracks.c.original_filename.label("track_name"),
        )
        .select_from(
            playlists.outerjoin(
                playlist_tracks, playlist_tracks.c.playlist_id == playlists.c.id
            ).outerjoin(tracks, tracks.c.id == playlist_tracks.c.track_id)
        )
        .where(playlists.c.id == playlist_id, playlists.c.owner_id == owner_id)
        .order_by(playlist_tracks.c.position)
    )
    with engine.connect() as connection:
        rows = connection.execute(query).all()
    if not rows:
        raise PlaylistNotFound("Playlist not found")

    playlist = rows[0]
    return PlaylistContents(
        id=playlist.id,
        name=playlist.name,
        owner_id=playlist.owner_id,
        tracks=[
            PlaylistTrack(
                track_id=row.track_id, name=row.track_name, position=row.position
            )
            for row in rows
            if row.track_id is not None
        ],
    )


def add_track_to_playlist(
    engine: Engine, playlist_id: UUID, owner_id: UUID, track_id: UUID
) -> PlaylistTrack:
    owned_playlist = (
        select(playlists.c.id)
        .where(playlists.c.id == playlist_id, playlists.c.owner_id == owner_id)
        .with_for_update()
    )
    track = (
        select(tracks.c.original_filename)
        .where(tracks.c.id == track_id)
        .with_for_update(read=True, key_share=True)
    )
    next_position = (
        select(func.coalesce(func.max(playlist_tracks.c.position), 0) + 1)
        .where(playlist_tracks.c.playlist_id == playlist_id)
        .scalar_subquery()
    )
    append = (
        insert(playlist_tracks)
        .values(playlist_id=playlist_id, track_id=track_id, position=next_position)
        .on_conflict_do_nothing(
            index_elements=[playlist_tracks.c.playlist_id, playlist_tracks.c.track_id]
        )
        .returning(playlist_tracks.c.position)
    )
    with engine.begin() as connection:
        #Блокировка защищает порядок при одновременном добавлении
        if connection.scalar(owned_playlist) is None:
            raise PlaylistNotFound("Playlist not found")
        track_name = connection.scalar(track)
        if track_name is None:
            raise TrackNotFound("Track not found")
        position = connection.execute(append).scalar_one_or_none()
        if position is None:
            raise TrackAlreadyInPlaylist("Track already in playlist")
    return PlaylistTrack(track_id=track_id, name=track_name, position=position)
