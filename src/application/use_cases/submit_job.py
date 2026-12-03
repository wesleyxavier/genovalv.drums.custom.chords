from __future__ import annotations

import json

from src.application.ports import JobRepository, PathValidator
from src.domain.entities import ProcessingJob, SourceType
from src.domain.exceptions import DomainValidationError
from src.domain.submission import parse_submission


class SubmitJobUseCase:
    def __init__(self, job_repo: JobRepository, path_validator: PathValidator) -> None:
        self._job_repo = job_repo
        self._path_validator = path_validator

    def execute(
        self,
        playlist: str | None = None,
        mp3: str | list[str] | None = None,
        lang: str = "pt",
        llm_model: str = "gemma",
        force: bool = False,
    ) -> ProcessingJob:
        source_type, source_ref, resolved_llm, resolved_lang = parse_submission(
            playlist=playlist, mp3=mp3, llm_model=llm_model, lang=lang
        )
        self._validate_local_paths(source_type, json.loads(source_ref))
        job = ProcessingJob(
            source_type=source_type,
            source_ref=source_ref,
            lang=resolved_lang,
            llm_model=resolved_llm,
            force=bool(force),
        )
        return self._job_repo.save(job)

    def _validate_local_paths(self, source_type: SourceType, payload: dict) -> None:
        if source_type == SourceType.LOCAL_DIR and not self._path_validator.exists(payload["playlist"]):
            raise DomainValidationError(f"Diretório/arquivo local inexistente: {payload['playlist']}")
        for mp3_path in payload.get("mp3") or []:
            if not self._path_validator.is_file(mp3_path):
                raise DomainValidationError(f"Arquivo MP3 inexistente: {mp3_path}")
