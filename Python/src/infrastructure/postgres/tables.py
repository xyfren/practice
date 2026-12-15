from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    LargeBinary,
    MetaData,
    Table,
    Text,
    UniqueConstraint,
    Uuid,
    text,
)

metadata = MetaData()

users = Table(
    "users",
    metadata,
    Column("id", Uuid(), server_default=text("gen_random_uuid()"), primary_key=True),
    Column("username", Text(), nullable=False),
    Column("password", Text()),
    CheckConstraint(
        """username COLLATE "C" ~ '^[a-z0-9_]{3,32}$'""",
        name="ck_users_username_format",
    ),
    UniqueConstraint("username", name="uq_users_username"),
)

user_sessions = Table(
    "user_sessions",
    metadata,
    Column("token_hash", LargeBinary(), primary_key=True),
    Column(
        "user_id", Uuid(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    ),
    Column("expires_at", DateTime(timezone=True), nullable=False),
    Index("ix_user_sessions_user_id", "user_id"),
)

artists = Table(
    "artists",
    metadata,
    Column("id", Uuid(), server_default=text("gen_random_uuid()"), primary_key=True),
    Column("name", Text(), nullable=False),
)

tracks = Table(
    "tracks",
    metadata,
    Column("id", Uuid(), primary_key=True),
    Column("title", Text(), nullable=False),
    Column("original_filename", Text(), nullable=False),
    Column("artist_id", Uuid(), ForeignKey("artists.id", ondelete="SET NULL")),
    Index("ix_tracks_artist_id", "artist_id"),
)

listenings = Table(
    "listenings",
    metadata,
    Column("id", Uuid(), server_default=text("gen_random_uuid()"), primary_key=True),
    Column(
        "user_id", Uuid(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    ),
    Column(
        "track_id", Uuid(), ForeignKey("tracks.id", ondelete="CASCADE"), nullable=False
    ),
    Column(
        "listened_at",
        DateTime(timezone=True),
        server_default=text("now()"),
        nullable=False,
    ),
    Index("ix_listenings_user_time", "user_id", "listened_at", "id"),
    Index("ix_listenings_track_id", "track_id"),
)


playlists = Table(
    "playlists",
    metadata,
    Column("id", Uuid(), server_default=text("gen_random_uuid()"), primary_key=True),
    Column("name", Text(), nullable=False),
    Column("owner_id", Uuid(), ForeignKey("users.id", name="fk_playlists_owner_id")),
    CheckConstraint(
        "owner_id IS NOT NULL",
        name="ck_playlists_owner_required",
        postgresql_not_valid=True,
    ),
    Index("ix_playlists_owner_id", "owner_id"),
)

playlist_tracks = Table(
    "playlist_tracks",
    metadata,
    Column(
        "playlist_id",
        Uuid(),
        ForeignKey("playlists.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "track_id",
        Uuid(),
        ForeignKey("tracks.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column("position", Integer(), nullable=False),
    CheckConstraint("position >= 1", name="ck_playlist_tracks_positive_position"),
    UniqueConstraint(
        "playlist_id", "position", name="uq_playlist_tracks_position", deferrable=True
    ),
    Index("ix_playlist_tracks_track_id", "track_id"),
)
