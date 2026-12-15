package practice.domain.models;

import java.util.Objects;

public record PlaylistTrack(Track track, int position) {
    public PlaylistTrack {
        Objects.requireNonNull(track);
        if (position < 1) {
            throw new IllegalArgumentException("Track position must be positive");
        }
    }
}
