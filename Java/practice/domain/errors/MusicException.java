package practice.domain.errors;

@SuppressWarnings("serial")
public abstract class MusicException extends RuntimeException {
    protected MusicException(String message) {
        super(message);
    }

    public static final class UserNotFound extends MusicException {
        public UserNotFound() {
            super("User not found");
        }
    }

    public static final class TrackNotFound extends MusicException {
        public TrackNotFound() {
            super("Track not found");
        }
    }
}
