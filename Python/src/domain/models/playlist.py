from dataclasses import dataclass
from uuid import UUID


class PlaylistNotFound(LookupError):
    pass


class TrackAlreadyInPlaylist(ValueError):
    pass


@dataclass(frozen=True)
class Playlist:
    id: UUID
    name: str
    owner_id: UUID


@dataclass(frozen=True)
class PlaylistTrack:
    track_id: UUID
    name: str
    position: int


@dataclass(frozen=True)
class PlaylistContents(Playlist):
    tracks: list[PlaylistTrack]
