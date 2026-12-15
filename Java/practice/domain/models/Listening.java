package practice.domain.models;

import java.time.Instant;
import java.util.Objects;
import java.util.UUID;

public record Listening(
        UUID id, UUID userId, UUID trackId, Instant listenedAt, String trackName) {
    public Listening {
        Objects.requireNonNull(id);
        Objects.requireNonNull(userId);
        Objects.requireNonNull(trackId);
        Objects.requireNonNull(listenedAt);
        Objects.requireNonNull(trackName);
    }
}
