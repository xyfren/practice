from collections.abc import Callable
from uuid import UUID

from src.domain.models.listening import Listening


def add_listening(
    user_id: UUID,
    track_id: UUID,
    save_listening: Callable[[UUID, UUID], Listening],
) -> Listening:
    #Каждый вызов создаёт отдельное событие
    return save_listening(user_id, track_id)
