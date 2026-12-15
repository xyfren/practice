package practice.domain.errors;

@SuppressWarnings("serial")
public abstract class PlaylistException extends MusicException {
    private PlaylistException(String message) {
        super(message);
    }

    public static final class InvalidName extends PlaylistException {
        public InvalidName(String message) {
            super(message);
        }
    }

    public static final class NotFound extends PlaylistException {
        public NotFound() {
            super("Playlist not found");
        }
    }

    public static final class DuplicateTrack extends PlaylistException {
        public DuplicateTrack() {
            super("Track already in playlist");
        }
    }
}
