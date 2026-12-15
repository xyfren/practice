from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class Listening:
    id: UUID
    user_id: UUID
    track_id: UUID
    listened_at: datetime
    track_name: str
