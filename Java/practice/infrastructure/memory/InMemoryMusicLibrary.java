package practice.infrastructure.memory;

import java.util.Collection;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Function;
import java.util.stream.Collectors;

import practice.application.ports.ListeningRepository;
import practice.application.ports.PlaylistRepository;
import practice.application.ports.TrackCatalog;
import practice.application.ports.UserCatalog;
import practice.domain.models.Listening;
import practice.domain.models.Playlist;
import practice.domain.models.Track;
import practice.domain.models.User;

public final class InMemoryMusicLibrary
        implements PlaylistRepository, TrackCatalog, UserCatalog, ListeningRepository {
    private final Map<UUID, Track> catalog;
    private final Map<UUID, User> users;
    private final Map<UUID, Playlist> playlists = new ConcurrentHashMap<>();
    private final Map<UUID, Listening> listenings = new ConcurrentHashMap<>();

    public InMemoryMusicLibrary(Collection<User> users, Collection<Track> tracks) {
        this.users = users.stream()
                .collect(Collectors.toUnmodifiableMap(User::id, Function.identity()));
        catalog = tracks.stream()
                .collect(Collectors.toUnmodifiableMap(Track::id, Function.identity()));
    }

    @Override
    public void addPlaylist(Playlist playlist) {
        if (playlists.putIfAbsent(playlist.getId(), playlist) != null) {
            throw new IllegalStateException("Playlist ID already exists");
        }
    }

    @Override
    public Optional<Playlist> getPlaylist(UUID playlistId) {
        return Optional.ofNullable(playlists.get(playlistId));
    }

    @Override
    public List<Playlist> getPlaylists(UUID ownerId) {
        return playlists.values().stream()
                .filter(playlist -> playlist.getOwnerId().equals(ownerId))
                .toList();
    }

    @Override
    public Optional<Track> getTrack(UUID trackId) {
        return Optional.ofNullable(catalog.get(trackId));
    }

    @Override
    public Optional<User> getUser(UUID userId) {
        return Optional.ofNullable(users.get(userId));
    }

    @Override
    public void addListening(Listening listening) {
        if (listenings.putIfAbsent(listening.id(), listening) != null) {
            throw new IllegalStateException("Listening ID already exists");
        }
    }

    @Override
    public List<Listening> getListeningHistory(UUID userId) {
        return listenings.values().stream()
                .filter(listening -> listening.userId().equals(userId))
                .toList();
    }
}
