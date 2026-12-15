from collections.abc import Callable
from uuid import UUID

from src.domain.models.listening import Listening


def get_listening_history(
    user_id: UUID, fetch_history: Callable[[UUID], list[Listening]]
) -> list[Listening]:
    #Только своя история, новые записи первыми
    return fetch_history(user_id)
