from collections.abc import Callable
from uuid import UUID

from src.domain.models.playlist import Playlist


def get_playlists(
    owner_id: UUID, fetch_playlists: Callable[[UUID], list[Playlist]]
) -> list[Playlist]:
    #Только свои плейлисты, по названию и UUID
    return fetch_playlists(owner_id)
