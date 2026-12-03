from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.application.pipeline import PipelineContext, PipelineHandler
from src.application.ports import (
    ArtifactStore,
    JobRepository,
    PlaylistDownloader,
    PreflightChecker,
    TrackRepository,
)
from src.domain.entities import JobStatus, ProcessingJob, SourceType, TrackResult
from src.domain.submission import sanitize_folder_name


class RunWorkerUseCase:
    def __init__(
        self,
        job_repo: JobRepository,
        track_repo: TrackRepository,
        preflight: PreflightChecker,
        downloader: PlaylistDownloader,
        store: ArtifactStore,
        pipeline: PipelineHandler,
    ) -> None:
        self._job_repo = job_repo
        self._track_repo = track_repo
        self._preflight = preflight
        self._downloader = downloader
        self._store = store
        self._pipeline = pipeline

    def recover_stale_jobs(self) -> int:
        stale = self._job_repo.list_running()
        for job in stale:
            job.fail("Worker reiniciado durante execução anterior.")
            self._job_repo.save(job)
        return len(stale)

    def process_next(self) -> ProcessingJob | None:
        self._preflight.check()
        job = self._job_repo.next_pending()
        if job is None:
            return None

        job.start(step="resolve_targets")
        self._job_repo.save(job)

        try:
            targets = self._resolve_targets(job)
            if not targets:
                raise RuntimeError("Nenhuma faixa MP3 resolvida para o job.")
            dictionary = self._store.load_dictionary()
            for playlist_name, mp3_path in targets:
                self._process_track(job, playlist_name, mp3_path, dictionary)
            job.complete()
        except Exception as exc:
            job.fail(str(exc))

        return self._job_repo.save(job)

    def _process_track(
        self, job: ProcessingJob, playlist_name: str, mp3_path: Path, dictionary: dict[str, Any]
    ) -> None:
        track_id = sanitize_folder_name(mp3_path.stem)
        track = TrackResult(
            job_id=job.id,
            playlist_name=playlist_name,
            track_id=track_id,
            title=mp3_path.stem,
            source_path=str(mp3_path),
            status=JobStatus.RUNNING,
        )
        self._track_repo.save(track)
        ctx = self._build_context(job, playlist_name, track_id, mp3_path, dictionary)

        try:
            self._pipeline.handle(ctx)
        except Exception as exc:
            self._mark_track_failed(track, ctx, exc)
            raise

        self._mark_track_completed(track, ctx)

    def _build_context(
        self, job: ProcessingJob, playlist_name: str, track_id: str, mp3_path: Path, dictionary: dict[str, Any]
    ) -> PipelineContext:
        work_dir = self._store.work_dir(playlist_name, track_id)
        return PipelineContext(
            playlist_name=playlist_name,
            track_id=track_id,
            track_title=mp3_path.stem,
            source_mp3=mp3_path,
            work_dir=work_dir,
            out_dir=self._store.out_dir(playlist_name, track_id),
            lang=job.lang,
            llm_model=job.llm_model,
            force=job.force,
            store=self._store,
            dictionary=dictionary,
            manifest=self._store.load_json(work_dir / "manifest.json", {}) or {},
        )

    def _mark_track_completed(self, track: TrackResult, ctx: PipelineContext) -> None:
        track.status = JobStatus.COMPLETED
        track.bpm = ctx.bpm
        track.step_statuses = ctx.step_statuses
        track.out_cifra_path = str(ctx.out_cifra) if ctx.out_cifra else None
        track.out_drums_path = str(ctx.out_drums) if ctx.out_drums else None
        track.out_no_drums_path = str(ctx.out_no_drums) if ctx.out_no_drums else None
        track.log_path = str(ctx.log_path) if ctx.log_path else None
        self._track_repo.save(track)

    def _mark_track_failed(self, track: TrackResult, ctx: PipelineContext, exc: Exception) -> None:
        track.status = JobStatus.FAILED
        track.step_statuses = ctx.step_statuses
        track.log_path = str(ctx.log_path) if ctx.log_path else None
        track.error_message = str(exc)
        self._track_repo.save(track)

    def _resolve_targets(self, job: ProcessingJob) -> list[tuple[str, Path]]:
        payload = json.loads(job.source_ref)
        targets: list[tuple[str, Path]] = []
        seen: set[Path] = set()

        playlist = payload.get("playlist")
        if playlist:
            self._append_playlist_targets(job.source_type, playlist, targets, seen)

        for item in payload.get("mp3") or []:
            path = Path(item).resolve()
            if path not in seen and path.is_file():
                seen.add(path)
                targets.append((sanitize_folder_name(path.parent.name), path))
        return targets

    def _append_playlist_targets(
        self, source_type: SourceType, playlist: str, targets: list[tuple[str, Path]], seen: set[Path]
    ) -> None:
        if source_type == SourceType.PLAYLIST_URL:
            pl_name, files = self._downloader.download(playlist)
        else:
            pl_path = Path(playlist).resolve()
            if pl_path.is_dir():
                pl_name = sanitize_folder_name(pl_path.name)
                files = self._store.list_mp3s_in_dir(pl_path)
            elif pl_path.is_file():
                pl_name = sanitize_folder_name(pl_path.parent.name)
                files = [pl_path]
            else:
                files = []
                pl_name = ""

        for file_path in files:
            resolved = file_path.resolve()
            if resolved not in seen:
                seen.add(resolved)
                targets.append((pl_name, resolved))
