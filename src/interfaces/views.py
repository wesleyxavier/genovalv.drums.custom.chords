from __future__ import annotations

from pathlib import Path

from django.conf import settings
from django.http import FileResponse
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from src.application.exceptions import ArtifactNotReadyError, ResourceNotFoundError
from src.application.use_cases import (
    DownloadArtifactUseCase,
    GetJobDetailUseCase,
    GetJobHistoryUseCase,
    SubmitJobUseCase,
)
from src.domain.entities import ProcessingJob, TrackResult
from src.domain.exceptions import DomainValidationError
from src.infrastructure.repositories import DjangoJobRepository, DjangoTrackRepository
from src.infrastructure.storage import LocalArtifactStore, LocalPathValidator

from .serializers import JobSubmissionSerializer


def _serialize_job(job: ProcessingJob) -> dict:
    return {
        "job_id": job.id,
        "source_type": job.source_type.value,
        "source_ref": job.source_ref,
        "lang": job.lang,
        "llm_model": job.llm_model.value,
        "force": job.force,
        "status": job.status.value,
        "current_step": job.current_step,
        "error_message": job.error_message,
        "created_at": job.created_at.isoformat(),
        "finished_at": job.finished_at.isoformat() if job.finished_at else None,
        "status_url": f"/api/jobs/{job.id}/",
    }


def _serialize_track(track: TrackResult) -> dict:
    return {
        "id": track.id,
        "playlist_name": track.playlist_name,
        "track_id": track.track_id,
        "title": track.title,
        "bpm": track.bpm,
        "status": track.status.value,
        "step_statuses": track.step_statuses,
        "error_message": track.error_message,
        "downloads": {
            "cifra": f"/api/tracks/{track.id}/download/cifra/" if track.out_cifra_path else None,
            "drums": f"/api/tracks/{track.id}/download/drums/" if track.out_drums_path else None,
            "no_drums": f"/api/tracks/{track.id}/download/no_drums/" if track.out_no_drums_path else None,
        },
    }


class JobListCreateView(APIView):
    def get(self, request: Request) -> Response:
        job_status = request.query_params.get("status")
        limit = int(request.query_params.get("limit", 50))
        offset = int(request.query_params.get("offset", 0))
        use_case = GetJobHistoryUseCase(DjangoJobRepository())
        jobs = use_case.execute(status=job_status, limit=limit, offset=offset)
        return Response({"results": [_serialize_job(j) for j in jobs]}, status=status.HTTP_200_OK)

    def post(self, request: Request) -> Response:
        serializer = JobSubmissionSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"detail": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        use_case = SubmitJobUseCase(DjangoJobRepository(), LocalPathValidator())
        try:
            job = use_case.execute(
                playlist=data.get("playlist"),
                mp3=data.get("mp3"),
                lang=data.get("lang", "pt"),
                llm_model=data.get("llm_model", "gemma"),
                force=bool(data.get("force", False)),
            )
        except DomainValidationError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as exc:
            return Response({"detail": f"Erro ao persistir job: {exc}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response(
            {
                "job_id": job.id,
                "status": job.status.value,
                "status_url": f"/api/jobs/{job.id}/",
            },
            status=status.HTTP_202_ACCEPTED,
        )


class JobDetailView(APIView):
    def get(self, request: Request, job_id: str) -> Response:
        use_case = GetJobDetailUseCase(DjangoJobRepository(), DjangoTrackRepository())
        try:
            job, tracks = use_case.execute(str(job_id))
        except ResourceNotFoundError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_404_NOT_FOUND)

        payload = _serialize_job(job)
        payload["tracks"] = [_serialize_track(t) for t in tracks]
        return Response(payload, status=status.HTTP_200_OK)


class TrackArtifactDownloadView(APIView):
    def get(self, request: Request, track_id: str, artifact: str) -> Response | FileResponse:
        store = LocalArtifactStore(Path(settings.BASE_DIR))
        use_case = DownloadArtifactUseCase(DjangoTrackRepository(), store)
        try:
            file_path = use_case.execute(str(track_id), artifact)
        except DomainValidationError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except ArtifactNotReadyError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_409_CONFLICT)
        except ResourceNotFoundError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_404_NOT_FOUND)

        content_type = "text/markdown; charset=utf-8" if artifact == "cifra" else "audio/mpeg"
        return FileResponse(file_path.open("rb"), as_attachment=True, filename=file_path.name, content_type=content_type)
