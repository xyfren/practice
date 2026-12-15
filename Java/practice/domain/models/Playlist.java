package practice.domain.models;

import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;
import java.util.UUID;
import java.util.regex.Pattern;

import practice.domain.errors.PlaylistException;

public final class Playlist {
    private static final Pattern OUTER_WHITESPACE =
            Pattern.compile("(?U)^[\\s\\x1c-\\x1f]+|[\\s\\x1c-\\x1f]+\\z");

    private final UUID id;
    private final UUID ownerId;
    private final String name;
    private final List<PlaylistTrack> tracks = new ArrayList<>();

    public Playlist(UUID id, UUID ownerId, String name) {
        this.id = Objects.requireNonNull(id);
        this.ownerId = Objects.requireNonNull(ownerId);
        this.name = normalizeName(name);
    }

    public UUID getId() {
        return id;
    }

    public UUID getOwnerId() {
        return ownerId;
    }

    public String getName() {
        return name;
    }

    public synchronized List<PlaylistTrack> getTracks() {
        return List.copyOf(tracks);
    }

    public synchronized PlaylistTrack addTrack(Track track) {
        int lastPosition = 0;
        for (PlaylistTrack entry : tracks) {
            if (entry.track().id().equals(track.id())) {
                throw new PlaylistException.DuplicateTrack();
            }
            lastPosition = Math.max(lastPosition, entry.position());
        }

        PlaylistTrack entry = new PlaylistTrack(track, Math.incrementExact(lastPosition));
        tracks.add(entry);
        return entry;
    }

    private static String normalizeName(String name) {
        String trimmed = OUTER_WHITESPACE.matcher(Objects.requireNonNull(name)).replaceAll("");
        if (trimmed.isEmpty() || trimmed.indexOf('\0') >= 0) {
            throw new PlaylistException.InvalidName("Playlist name must be non-empty text");
        }
        if (!StandardCharsets.UTF_8.newEncoder().canEncode(trimmed)) {
            throw new PlaylistException.InvalidName("Playlist name must be valid Unicode");
        }
        return trimmed;
    }
}
