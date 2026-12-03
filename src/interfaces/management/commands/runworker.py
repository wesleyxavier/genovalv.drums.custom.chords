from __future__ import annotations

import time
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from src.application.pipeline import build_default_pipeline
from src.application.use_cases import RunWorkerUseCase
from src.infrastructure.adapters import (
    DemucsSeparator,
    FfmpegNumpyDrumDetector,
    LibrosaBeatTracker,
    LlamaCppReviewer,
    SystemPreflightChecker,
    WhisperTranscriber,
    YtDlpDownloader,
)
from src.infrastructure.repositories import DjangoJobRepository, DjangoTrackRepository
from src.infrastructure.storage import LocalArtifactStore


class Command(BaseCommand):
    help = "Executa worker sequencial único consumindo jobs PENDING do SQLite."

    def add_arguments(self, parser) -> None:
        parser.add_argument("--once", action="store_true", help="Processa apenas 1 job e encerra.")
        parser.add_argument("--poll-interval", type=float, default=2.0, help="Intervalo de polling em segundos.")

    def handle(self, *args, **options) -> None:
        base_dir = Path(settings.BASE_DIR)
        llm_url = getattr(settings, "LLM_API_URL", "http://localhost:11435/v1/chat/completions")

        store = LocalArtifactStore(base_dir)
        pipeline = build_default_pipeline(
            separator=DemucsSeparator(),
            transcriber=WhisperTranscriber(),
            beat_tracker=LibrosaBeatTracker(),
            detector=FfmpegNumpyDrumDetector(),
            llm_reviewer=LlamaCppReviewer(llm_url=llm_url),
        )
        worker = RunWorkerUseCase(
            job_repo=DjangoJobRepository(),
            track_repo=DjangoTrackRepository(),
            preflight=SystemPreflightChecker(),
            downloader=YtDlpDownloader(base_dir / "work" / "_downloads"),
            store=store,
            pipeline=pipeline,
        )

        recovered = worker.recover_stale_jobs()
        if recovered:
            self.stdout.write(self.style.WARNING(f"Jobs presos em RUNNING marcados como FAILED: {recovered}"))

        once = bool(options.get("once"))
        interval = float(options.get("poll_interval", 2.0))

        while True:
            job = worker.process_next()
            if job is not None:
                self.stdout.write(f"[worker] job={job.id} status={job.status.value}")
            elif once:
                break
            else:
                time.sleep(interval)
            if once:
                break
