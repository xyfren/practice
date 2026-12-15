package practice.domain.models;

import java.util.Objects;
import java.util.UUID;

public record Track(UUID id, String name) {
    public Track {
        Objects.requireNonNull(id);
        Objects.requireNonNull(name);
    }
}
