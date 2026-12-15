package practice.application.ports;

import java.util.Optional;
import java.util.UUID;

import practice.domain.models.Track;

public interface TrackCatalog {
    Optional<Track> getTrack(UUID trackId);
}
