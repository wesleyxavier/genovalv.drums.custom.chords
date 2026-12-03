from __future__ import annotations

from src.domain.entities import JobStatus, LlmModel, ProcessingJob, SourceType, TrackResult

from .models import ProcessingJobModel, TrackResultModel


def _to_job_entity(row: ProcessingJobModel) -> ProcessingJob:
    return ProcessingJob(
        id=row.id,
        source_type=SourceType(row.source_type),
        source_ref=row.source_ref,
        lang=row.lang,
        llm_model=LlmModel(row.llm_model),
        force=bool(row.force),
        status=JobStatus(row.status),
        current_step=row.current_step,
        error_message=row.error_message,
        created_at=row.created_at,
        finished_at=row.finished_at,
    )


def _to_track_entity(row: TrackResultModel) -> TrackResult:
    return TrackResult(
        id=row.id,
        job_id=row.job_id,
        playlist_name=row.playlist_name,
        track_id=row.track_id,
        title=row.title,
        source_path=row.source_path,
        bpm=row.bpm,
        status=JobStatus(row.status),
        step_statuses=dict(row.step_statuses or {}),
        out_cifra_path=row.out_cifra_path,
        out_drums_path=row.out_drums_path,
        out_no_drums_path=row.out_no_drums_path,
        log_path=row.log_path,
        error_message=row.error_message,
    )


class DjangoJobRepository:
    def save(self, job: ProcessingJob) -> ProcessingJob:
        row, _ = ProcessingJobModel.objects.update_or_create(
            id=job.id,
            defaults={
                "source_type": job.source_type.value,
                "source_ref": job.source_ref,
                "lang": job.lang,
                "llm_model": job.llm_model.value,
                "force": job.force,
                "status": job.status.value,
                "current_step": job.current_step,
                "error_message": job.error_message,
                "created_at": job.created_at,
                "finished_at": job.finished_at,
            },
        )
        return _to_job_entity(row)

    def get_by_id(self, job_id: str) -> ProcessingJob | None:
        row = ProcessingJobModel.objects.filter(id=job_id).first()
        return _to_job_entity(row) if row else None

    def list_jobs(
        self, status: str | None = None, limit: int = 50, offset: int = 0
    ) -> list[ProcessingJob]:
        qs = ProcessingJobModel.objects.all()
        if status:
            qs = qs.filter(status=status.upper())
        return [_to_job_entity(r) for r in qs[offset : offset + limit]]

    def next_pending(self) -> ProcessingJob | None:
        row = ProcessingJobModel.objects.filter(status=JobStatus.PENDING.value).order_by("created_at").first()
        return _to_job_entity(row) if row else None

    def list_running(self) -> list[ProcessingJob]:
        return [
            _to_job_entity(r)
            for r in ProcessingJobModel.objects.filter(status=JobStatus.RUNNING.value)
        ]


class DjangoTrackRepository:
    def save(self, track: TrackResult) -> TrackResult:
        row, _ = TrackResultModel.objects.update_or_create(
            id=track.id,
            defaults={
                "job_id": track.job_id,
                "playlist_name": track.playlist_name,
                "track_id": track.track_id,
                "title": track.title,
                "source_path": track.source_path,
                "bpm": track.bpm,
                "status": track.status.value,
                "step_statuses": dict(track.step_statuses or {}),
                "out_cifra_path": track.out_cifra_path,
                "out_drums_path": track.out_drums_path,
                "out_no_drums_path": track.out_no_drums_path,
                "log_path": track.log_path,
                "error_message": track.error_message,
            },
        )
        return _to_track_entity(row)

    def get_by_id(self, track_id: str) -> TrackResult | None:
        row = TrackResultModel.objects.filter(id=track_id).first()
        return _to_track_entity(row) if row else None

    def list_by_job(self, job_id: str) -> list[TrackResult]:
        return [_to_track_entity(r) for r in TrackResultModel.objects.filter(job_id=job_id)]
