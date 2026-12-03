from __future__ import annotations

from src.application.exceptions import ResourceNotFoundError
from src.application.ports import JobRepository, TrackRepository
from src.domain.entities import ProcessingJob, TrackResult


class GetJobHistoryUseCase:
    def __init__(self, job_repo: JobRepository) -> None:
        self._job_repo = job_repo

    def execute(self, status: str | None = None, limit: int = 50, offset: int = 0) -> list[ProcessingJob]:
        return self._job_repo.list_jobs(status=status, limit=limit, offset=offset)


class GetJobDetailUseCase:
    def __init__(self, job_repo: JobRepository, track_repo: TrackRepository) -> None:
        self._job_repo = job_repo
        self._track_repo = track_repo

    def execute(self, job_id: str) -> tuple[ProcessingJob, list[TrackResult]]:
        job = self._job_repo.get_by_id(job_id)
        if job is None:
            raise ResourceNotFoundError(f"Job {job_id} não encontrado.")
        return job, self._track_repo.list_by_job(job_id)
