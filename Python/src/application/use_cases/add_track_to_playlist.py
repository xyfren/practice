from collections.abc import Callable
from uuid import UUID

from src.domain.models.playlist import PlaylistTrack


def add_track_to_playlist(
    playlist_id: UUID,
    owner_id: UUID,
    track_id: UUID,
    append_track: Callable[[UUID, UUID, UUID], PlaylistTrack],
) -> PlaylistTrack:
    #Только владелец, без повторов и с сохранением порядка
    return append_track(playlist_id, owner_id, track_id)
