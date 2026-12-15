package practice.application.usecases;

import java.util.Comparator;
import java.util.List;
import java.util.Objects;
import java.util.UUID;

import practice.application.ports.PlaylistRepository;
import practice.application.ports.TrackCatalog;
import practice.application.ports.UserCatalog;
import practice.domain.errors.MusicException;
import practice.domain.errors.PlaylistException;
import practice.domain.models.Playlist;
import practice.domain.models.PlaylistTrack;
import practice.domain.models.Track;

public final class PlaylistService {
    private final PlaylistRepository playlists;
    private final TrackCatalog catalog;
    private final UserCatalog users;

    public PlaylistService(PlaylistRepository playlists, TrackCatalog catalog, UserCatalog users) {
        this.playlists = Objects.requireNonNull(playlists);
        this.catalog = Objects.requireNonNull(catalog);
        this.users = Objects.requireNonNull(users);
    }

    public Playlist addPlaylist(String name, UUID ownerId) {
        users.getUser(ownerId).orElseThrow(MusicException.UserNotFound::new);
        Playlist playlist = new Playlist(UUID.randomUUID(), ownerId, name);
        playlists.addPlaylist(playlist);
        return playlist;
    }

    public List<Playlist> getPlaylists(UUID ownerId) {
        return playlists.getPlaylists(ownerId).stream()
                .sorted(Comparator.comparing(Playlist::getName)
                        .thenComparing(playlist -> playlist.getId().toString()))
                .toList();
    }

    public Playlist getPlaylist(UUID playlistId, UUID ownerId) {
        return playlists.getPlaylist(playlistId)
                .filter(playlist -> playlist.getOwnerId().equals(ownerId))
                .orElseThrow(PlaylistException.NotFound::new);
    }

    public PlaylistTrack addTrackToPlaylist(UUID playlistId, UUID ownerId, UUID trackId) {
        Playlist playlist = getPlaylist(playlistId, ownerId);
        Track track = catalog.getTrack(trackId).orElseThrow(MusicException.TrackNotFound::new);
        return playlist.addTrack(track);
    }
}
