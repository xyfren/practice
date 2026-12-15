package practice.application.usecases;

import java.time.Clock;
import java.time.Instant;
import java.util.Comparator;
import java.util.List;
import java.util.Objects;
import java.util.UUID;

import practice.application.ports.ListeningRepository;
import practice.application.ports.TrackCatalog;
import practice.application.ports.UserCatalog;
import practice.domain.errors.MusicException;
import practice.domain.models.Listening;
import practice.domain.models.Track;

public final class ListeningService {
    private final ListeningRepository listenings;
    private final TrackCatalog tracks;
    private final UserCatalog users;
    private final Clock clock;

    public ListeningService(
            ListeningRepository listenings, TrackCatalog tracks, UserCatalog users) {
        this(listenings, tracks, users, Clock.systemUTC());
    }

    public ListeningService(
            ListeningRepository listenings, TrackCatalog tracks, UserCatalog users, Clock clock) {
        this.listenings = Objects.requireNonNull(listenings);
        this.tracks = Objects.requireNonNull(tracks);
        this.users = Objects.requireNonNull(users);
        this.clock = Objects.requireNonNull(clock);
    }

    public Listening addListening(UUID userId, UUID trackId) {
        users.getUser(userId).orElseThrow(MusicException.UserNotFound::new);
        Track track = tracks.getTrack(trackId).orElseThrow(MusicException.TrackNotFound::new);
        Listening listening = new Listening(
                UUID.randomUUID(), userId, track.id(), Instant.now(clock), track.name());
        listenings.addListening(listening);
        return listening;
    }

    public List<Listening> getListeningHistory(UUID userId) {
        return listenings.getListeningHistory(userId).stream()
                .sorted(Comparator.comparing(Listening::listenedAt)
                        .thenComparing(listening -> listening.id().toString())
                        .reversed())
                .toList();
    }
}
