from collections.abc import Callable
from uuid import UUID

from src.domain.models.playlist import PlaylistContents


def get_playlist(
    playlist_id: UUID,
    owner_id: UUID,
    fetch_playlist: Callable[[UUID, UUID], PlaylistContents],
) -> PlaylistContents:
    #Чужой и отсутствующий плейлист дают одинаковую ошибку
    return fetch_playlist(playlist_id, owner_id)
