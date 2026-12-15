from collections.abc import Callable
from pathlib import Path
from uuid import UUID

from src.domain.models.track import TrackNotFound


def get_track_audio(track_id: UUID, find_audio: Callable[[UUID], Path | None]) -> Path:
    path = find_audio(track_id)
    if path is None:
        raise TrackNotFound("Track not found")
    return path
