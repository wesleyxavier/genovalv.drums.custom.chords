from __future__ import annotations

from pathlib import Path

from src.application.exceptions import ArtifactNotReadyError, ResourceNotFoundError
from src.application.ports import ArtifactStore, TrackRepository
from src.domain.exceptions import DomainValidationError


class DownloadArtifactUseCase:
    _VALID_ARTIFACTS = ("cifra", "drums", "no_drums")

    def __init__(self, track_repo: TrackRepository, store: ArtifactStore) -> None:
        self._track_repo = track_repo
        self._store = store

    def execute(self, track_id: str, artifact: str) -> Path:
        if artifact not in self._VALID_ARTIFACTS:
            raise DomainValidationError(f"Artefato inválido: {artifact!r}. Use: cifra, drums ou no_drums.")

        track = self._track_repo.get_by_id(track_id)
        if track is None:
            raise ResourceNotFoundError(f"Track {track_id} não encontrada.")

        raw_path = {
            "cifra": track.out_cifra_path,
            "drums": track.out_drums_path,
            "no_drums": track.out_no_drums_path,
        }.get(artifact)
        if not raw_path:
            raise ArtifactNotReadyError(f"Artefato {artifact} ainda não disponível para track {track_id}.")

        safe_path = self._store.resolve_safe_output(raw_path)
        if safe_path is None or not safe_path.is_file():
            raise ResourceNotFoundError(f"Arquivo de artefato não encontrado no disco: {raw_path}")
        return safe_path
