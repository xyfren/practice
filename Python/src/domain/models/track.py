from dataclasses import dataclass
from uuid import UUID


class TrackNotFound(LookupError):
    pass


@dataclass(frozen=True)
class Track:
    id: UUID
    title: str
    original_filename: str
    artist_id: UUID | None = None
