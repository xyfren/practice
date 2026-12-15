from collections.abc import Callable

from src.domain.models.track import Track


def get_tracks(fetch_tracks: Callable[[], list[Track]]) -> list[Track]:
    return fetch_tracks()
