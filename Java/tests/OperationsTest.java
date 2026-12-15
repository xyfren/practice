import java.util.List;
import java.util.UUID;

import practice.application.usecases.ListeningService;
import practice.application.usecases.PlaylistService;
import practice.domain.errors.PlaylistException;
import practice.domain.models.Playlist;
import practice.domain.models.Track;
import practice.domain.models.User;
import practice.infrastructure.memory.InMemoryMusicLibrary;

public final class OperationsTest {
    private static final UUID ALICE = UUID.fromString("00000000-0000-0000-0000-000000000001");
    private static final UUID BOB = UUID.fromString("00000000-0000-0000-0000-000000000002");
    private static final Track TRACK_X =
            new Track(UUID.fromString("00000000-0000-0000-0000-000000000101"), "Track X");
    private static final Track TRACK_Y =
            new Track(UUID.fromString("00000000-0000-0000-0000-000000000102"), "Track Y");

    private final InMemoryMusicLibrary library = new InMemoryMusicLibrary(
            List.of(new User(ALICE, "alice"), new User(BOB, "bob")),
            List.of(TRACK_X, TRACK_Y));
    private final PlaylistService playlists = new PlaylistService(library, library, library);
    private final ListeningService listenings = new ListeningService(library, library, library);

    public static void main(String[] args) {
        new OperationsTest().listsOnlyOwnPlaylistsInNameOrder();
        new OperationsTest().rejectsReadingAnotherUsersPlaylist();
        new OperationsTest().addsTracksInOrderWithoutDuplicates();
        new OperationsTest().keepsRepeatedListeningEventsInOwnHistory();
        System.out.println("Java: 4 tests passed");
    }

    private void listsOnlyOwnPlaylistsInNameOrder() {
        playlists.addPlaylist("  Mix  ", ALICE);
        playlists.addPlaylist("Alpha", ALICE);
        playlists.addPlaylist("Other", BOB);

        var result = playlists.getPlaylists(ALICE);

        check(result.stream().map(Playlist::getName).toList().equals(List.of("Alpha", "Mix")),
                "Expected Alpha and Mix in name order");
        check(result.stream().allMatch(p -> p.getOwnerId().equals(ALICE)), "Wrong playlist owner");
    }

    private void rejectsReadingAnotherUsersPlaylist() {
        var playlist = playlists.addPlaylist("Mix", ALICE);

        expectError(PlaylistException.NotFound.class,
                () -> playlists.getPlaylist(playlist.getId(), BOB));
    }

    private void addsTracksInOrderWithoutDuplicates() {
        var playlist = playlists.addPlaylist("Mix", ALICE);
        var id = playlist.getId();

        playlists.addTrackToPlaylist(id, ALICE, TRACK_X.id());
        playlists.addTrackToPlaylist(id, ALICE, TRACK_Y.id());
        expectError(PlaylistException.DuplicateTrack.class,
                () -> playlists.addTrackToPlaylist(id, ALICE, TRACK_X.id()));

        var result = playlists.getPlaylist(id, ALICE).getTracks();
        check(result.size() == 2, "Expected exactly two tracks");
        check(result.get(0).track().equals(TRACK_X) && result.get(0).position() == 1, "Expected X at 1");
        check(result.get(1).track().equals(TRACK_Y) && result.get(1).position() == 2, "Expected Y at 2");
    }

    private void keepsRepeatedListeningEventsInOwnHistory() {
        var first = listenings.addListening(ALICE, TRACK_X.id());
        var second = listenings.addListening(ALICE, TRACK_X.id());
        var history = listenings.getListeningHistory(ALICE);

        check(!first.id().equals(second.id()), "Expected separate event IDs");
        check(history.size() == 2 && history.containsAll(List.of(first, second)),
                "Expected both listening events in Alice's history");
        check(listenings.getListeningHistory(BOB).isEmpty(), "Bob's history must be empty");
    }

    private static void check(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }

    private static void expectError(Class<? extends RuntimeException> expected, Runnable action) {
        try {
            action.run();
        } catch (RuntimeException error) {
            if (expected.isInstance(error)) {
                return;
            }
            throw error;
        }
        throw new AssertionError("Expected " + expected.getSimpleName());
    }
}
