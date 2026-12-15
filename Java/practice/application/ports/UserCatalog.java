package practice.application.ports;

import java.util.Optional;
import java.util.UUID;

import practice.domain.models.User;

public interface UserCatalog {
    Optional<User> getUser(UUID userId);
}
