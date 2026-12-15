import os
import unittest
from functools import partial
from uuid import UUID, uuid4

from sqlalchemy import create_engine
from sqlalchemy.schema import CreateSchema, DropSchema

from src.application.use_cases.add_listening import add_listening
from src.application.use_cases.add_playlist import add_playlist
from src.application.use_cases.add_track_to_playlist import add_track_to_playlist
from src.application.use_cases.get_listening_history import get_listening_history
from src.application.use_cases.get_playlist import get_playlist
from src.application.use_cases.get_playlists import get_playlists
from src.domain.models.playlist import PlaylistNotFound, TrackAlreadyInPlaylist
from src.infrastructure.postgres.repositories import listenings, playlists
from src.infrastructure.postgres.tables import metadata, tracks, users

ALICE = UUID("00000000-0000-0000-0000-000000000001")
BOB = UUID("00000000-0000-0000-0000-000000000002")
TRACK_X = UUID("00000000-0000-0000-0000-000000000101")
TRACK_Y = UUID("00000000-0000-0000-0000-000000000102")


class MusicOperationsTest(unittest.TestCase):
    def setUp(self):
        database_url = os.getenv("PRACTICE_TEST_DB_URL")
        if not database_url:
            self.fail("Укажите PRACTICE_TEST_DB_URL по инструкции в README")

        engine = create_engine(database_url)
        self.addCleanup(engine.dispose)
        schema = f"practice_test_{uuid4().hex}"
        with engine.begin() as connection:
            connection.execute(CreateSchema(schema))
        self.addCleanup(self.drop_schema, engine, schema)

        self.db = engine.execution_options(schema_translate_map={None: schema})
        with self.db.begin() as connection:
            metadata.create_all(connection)
            connection.execute(
                users.insert(),
                [
                    {"id": ALICE, "username": "alice"},
                    {"id": BOB, "username": "bob"},
                ],
            )
            connection.execute(
                tracks.insert(),
                [
                    {"id": TRACK_X, "title": "Track X", "original_filename": "Track X"},
                    {"id": TRACK_Y, "title": "Track Y", "original_filename": "Track Y"},
                ],
            )

    @staticmethod
    def drop_schema(engine, schema):
        with engine.begin() as connection:
            connection.execute(DropSchema(schema, cascade=True))

    def add_test_playlist(self, name, owner=ALICE):
        return add_playlist(name, owner, partial(playlists.add_playlist, self.db))

    def add_test_track(self, playlist, track_id, owner=ALICE):
        repository = partial(playlists.add_track_to_playlist, self.db)
        return add_track_to_playlist(playlist.id, owner, track_id, repository)

    def get_test_tracks(self, playlist):
        repository = partial(playlists.get_playlist, self.db)
        return get_playlist(playlist.id, ALICE, repository).tracks

    def test_trims_playlist_name(self):
        playlist = self.add_test_playlist("  Mix  ")

        self.assertEqual(playlist.name, "Mix")

    def test_lists_only_own_playlists_in_name_order(self):
        self.add_test_playlist("Mix")
        self.add_test_playlist("Alpha")
        self.add_test_playlist("Other", BOB)

        result = get_playlists(ALICE, partial(playlists.get_playlists, self.db))

        self.assertEqual(
            [(playlist.name, playlist.owner_id) for playlist in result],
            [("Alpha", ALICE), ("Mix", ALICE)],
        )

    def test_rejects_reading_another_users_playlist(self):
        playlist = self.add_test_playlist("Mix")

        with self.assertRaises(PlaylistNotFound):
            get_playlist(playlist.id, BOB, partial(playlists.get_playlist, self.db))

    def test_adds_tracks_in_order(self):
        playlist = self.add_test_playlist("Mix")
        self.add_test_track(playlist, TRACK_X)
        self.add_test_track(playlist, TRACK_Y)

        tracks = self.get_test_tracks(playlist)
        self.assertEqual(
            [(track.track_id, track.position) for track in tracks],
            [(TRACK_X, 1), (TRACK_Y, 2)],
        )

    def test_rejects_duplicate_track(self):
        playlist = self.add_test_playlist("Mix")
        self.add_test_track(playlist, TRACK_X)

        with self.assertRaises(TrackAlreadyInPlaylist):
            self.add_test_track(playlist, TRACK_X)

        self.assertEqual([track.track_id for track in self.get_test_tracks(playlist)], [TRACK_X])

    def test_rejects_adding_track_to_another_users_playlist(self):
        playlist = self.add_test_playlist("Mix")

        with self.assertRaises(PlaylistNotFound):
            self.add_test_track(playlist, TRACK_X, BOB)

        self.assertEqual(self.get_test_tracks(playlist), [])

    def test_keeps_repeated_listening_events(self):
        save = partial(listenings.add_listening, self.db)
        get_history = partial(listenings.get_listening_history, self.db)

        first = add_listening(ALICE, TRACK_X, save)
        second = add_listening(ALICE, TRACK_X, save)

        self.assertNotEqual(first.id, second.id)
        self.assertCountEqual(get_listening_history(ALICE, get_history), [first, second])

    def test_lists_only_own_listening_events(self):
        save = partial(listenings.add_listening, self.db)
        add_listening(ALICE, TRACK_X, save)
        bobs_listening = add_listening(BOB, TRACK_Y, save)

        get_history = partial(listenings.get_listening_history, self.db)
        self.assertEqual(get_listening_history(BOB, get_history), [bobs_listening])
