package practice.application.ports;

import java.util.List;
import java.util.Optional;
import java.util.UUID;

import practice.domain.models.Playlist;

public interface PlaylistRepository {
    void addPlaylist(Playlist playlist);

    Optional<Playlist> getPlaylist(UUID playlistId);

    List<Playlist> getPlaylists(UUID ownerId);
}
