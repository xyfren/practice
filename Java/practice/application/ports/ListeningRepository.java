package practice.application.ports;

import java.util.List;
import java.util.UUID;

import practice.domain.models.Listening;

public interface ListeningRepository {
    void addListening(Listening listening);

    List<Listening> getListeningHistory(UUID userId);
}
