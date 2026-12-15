from collections.abc import Callable
from contextlib import AbstractContextManager
from pathlib import PurePosixPath
from typing import BinaryIO
from uuid import UUID, uuid4

from src.domain.models.track import Track


class UnsupportedAudioFormat(ValueError):
    pass


def add_track(
    filename: str | None,
    audio: BinaryIO,
    add_track_in_repository: Callable[[Track], AbstractContextManager[None]],
    add_audio: Callable[[UUID, BinaryIO], None],
) -> Track:
    filename = (filename or "").replace("\\", "/").rsplit("/", 1)[-1]
    path = PurePosixPath(filename)
    if path.suffix.lower() != ".mp3":
        raise UnsupportedAudioFormat("Only MP3 files are supported")

    track = Track(
        id=uuid4(), title=path.stem.strip() or filename, original_filename=filename
    )
    with add_track_in_repository(track):
        add_audio(track.id, audio)
    return track
