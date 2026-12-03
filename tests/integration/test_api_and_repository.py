from pathlib import Path
from tempfile import TemporaryDirectory

from django.test import override_settings
from rest_framework.test import APITestCase

from src.domain.entities import JobStatus, ProcessingJob, SourceType, TrackResult
from src.infrastructure.repositories import DjangoJobRepository, DjangoTrackRepository


class TestJobsApiAndRepository(APITestCase):
    def test_post_and_get_jobs_sqlite_history(self):
        bad = self.client.post("/api/jobs/", {}, format="json")
        self.assertEqual(bad.status_code, 400)

        res = self.client.post(
            "/api/jobs/",
            {"playlist": "https://youtube.com/playlist?list=xyz", "llm_model": "qwen3.6"},
            format="json",
        )
        self.assertEqual(res.status_code, 202)
        job_id = res.data["job_id"]
        self.assertEqual(res.data["status"], "PENDING")

        hist = self.client.get("/api/jobs/?status=PENDING")
        self.assertEqual(hist.status_code, 200)
        self.assertEqual(len(hist.data["results"]), 1)
        self.assertEqual(hist.data["results"][0]["job_id"], job_id)

        detail = self.client.get(f"/api/jobs/{job_id}/")
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.data["llm_model"], "qwen3.6")

        missing = self.client.get("/api/jobs/00000000-0000-0000-0000-000000000000/")
        self.assertEqual(missing.status_code, 404)

    def test_download_artifact_endpoint(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            out_file = base / "out" / "culto" / "song1" / "song1-cifra.md"
            out_file.parent.mkdir(parents=True, exist_ok=True)
            out_file.write_text("# Song 1 | BPM 120.0 | 4/4\nL-cbh\nAleluia\n", encoding="utf-8")

            job_repo = DjangoJobRepository()
            track_repo = DjangoTrackRepository()
            job = ProcessingJob(source_type=SourceType.PLAYLIST_URL, source_ref='{"playlist":"https://x","mp3":[]}')
            job.start()
            job.complete()
            job_repo.save(job)

            track = TrackResult(
                job_id=job.id,
                playlist_name="culto",
                track_id="song1",
                title="Song 1",
                source_path="song1.mp3",
                bpm=120.0,
                status=JobStatus.COMPLETED,
                out_cifra_path=str(out_file),
            )
            track_repo.save(track)

            with override_settings(BASE_DIR=base):
                ok = self.client.get(f"/api/tracks/{track.id}/download/cifra/")
                self.assertEqual(ok.status_code, 200)
                body = b"".join(ok.streaming_content)
                ok.close()
                self.assertIn(b"L-cbh", body)
                not_ready = self.client.get(f"/api/tracks/{track.id}/download/drums/")
                self.assertEqual(not_ready.status_code, 409)
                bad_art = self.client.get(f"/api/tracks/{track.id}/download/invalid/")
                self.assertEqual(bad_art.status_code, 400)
