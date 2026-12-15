from collections.abc import Callable
from uuid import UUID

from src.domain.models.playlist import Playlist


class InvalidPlaylistName(ValueError):
    pass


def add_playlist(
    name: str,
    owner_id: UUID,
    save_playlist: Callable[[str, UUID], UUID],
) -> Playlist:
    name = name.strip()
    if not name or "\0" in name:
        raise InvalidPlaylistName("Playlist name must be non-empty text")
    try:
        name.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise InvalidPlaylistName("Playlist name must be valid Unicode") from exc

    playlist_id = save_playlist(name, owner_id)
    return Playlist(id=playlist_id, name=name, owner_id=owner_id)
