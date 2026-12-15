package practice.domain.models;

import java.util.Objects;
import java.util.UUID;

public record User(UUID id, String username) {
    public User {
        Objects.requireNonNull(id);
        Objects.requireNonNull(username);
    }
}
