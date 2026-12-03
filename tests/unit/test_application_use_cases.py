import tempfile
import unittest
from pathlib import Path

from src.application.exceptions import ArtifactNotReadyError
from src.application.use_cases import (
    DownloadArtifactUseCase,
    RunWorkerUseCase,
    SubmitJobUseCase,
)
from src.domain.entities import JobStatus, ProcessingJob, TrackResult
from src.domain.exceptions import DomainValidationError


class InMemoryJobRepo:
    def __init__(self) -> None:
        self.items: dict[str, ProcessingJob] = {}

    def save(self, job: ProcessingJob) -> ProcessingJob:
        self.items[job.id] = job
        return job

    def get_by_id(self, job_id: str):
        return self.items.get(job_id)

    def list_jobs(self, status=None, limit=50, offset=0):
        vals = list(self.items.values())
        if status:
            vals = [j for j in vals if j.status.value == status.upper()]
        return vals[offset : offset + limit]

    def next_pending(self):
        for j in self.items.values():
            if j.status == JobStatus.PENDING:
                return j
        return None

    def list_running(self):
        return [j for j in self.items.values() if j.status == JobStatus.RUNNING]


class InMemoryTrackRepo:
    def __init__(self) -> None:
        self.items: dict[str, TrackResult] = {}

    def save(self, track: TrackResult) -> TrackResult:
        self.items[track.id] = track
        return track

    def get_by_id(self, track_id: str):
        return self.items.get(track_id)

    def list_by_job(self, job_id: str):
        return [t for t in self.items.values() if t.job_id == job_id]


class FakePathValidator:
    def __init__(self, existing: set[str]) -> None:
        self._existing = existing

    def exists(self, path: str) -> bool:
        return path in self._existing

    def is_dir(self, path: str) -> bool:
        return path in self._existing

    def is_file(self, path: str) -> bool:
        return path in self._existing


class FakePreflight:
    def check(self) -> None:
        return None


class FakeDownloader:
    def __init__(self, mp3: Path) -> None:
        self.mp3 = mp3

    def download(self, url: str):
        return "TestPlaylist", [self.mp3]


class FakePipeline:
    def handle(self, ctx):
        ctx.bpm = 120.0
        ctx.out_cifra = ctx.out_dir / f"{ctx.track_id}-cifra.md"
        ctx.out_drums = ctx.out_dir / f"{ctx.track_id}-drums.mp3"
        ctx.out_no_drums = ctx.out_dir / f"{ctx.track_id}-no_drums.mp3"
        for p in (ctx.out_cifra, ctx.out_drums, ctx.out_no_drums):
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("ok", encoding="utf-8")
        return ctx


class FakeStore:
    def __init__(self, root: Path) -> None:
        self.root = root

    def work_dir(self, playlist: str, track_id: str) -> Path:
        p = self.root / "work" / playlist / track_id
        p.mkdir(parents=True, exist_ok=True)
        return p

    def out_dir(self, playlist: str, track_id: str) -> Path:
        p = self.root / "out" / playlist / track_id
        p.mkdir(parents=True, exist_ok=True)
        return p

    def load_dictionary(self):
        return {}

    def load_json(self, path: Path, default=None):
        return default

    def save_json_atomic(self, path: Path, data):
        pass

    def save_text_atomic(self, path: Path, content: str):
        pass

    def append_log(self, log_path: Path, message: str):
        pass

    def list_mp3s_in_dir(self, directory: Path):
        return []

    def resolve_safe_output(self, file_path: str):
        cand = Path(file_path).resolve()
        out_root = (self.root / "out").resolve()
        try:
            cand.relative_to(out_root)
            return cand
        except ValueError:
            return None

    def file_exists_nonempty(self, path: Path) -> bool:
        return path.exists()


class TestApplicationUseCases(unittest.TestCase):
    def test_submit_and_worker_sequential_and_download(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mp3 = root / "song.mp3"
            mp3.write_bytes(b"mp3")

            job_repo = InMemoryJobRepo()
            track_repo = InMemoryTrackRepo()
            submit = SubmitJobUseCase(job_repo, FakePathValidator({str(mp3)}))

            with self.assertRaises(DomainValidationError):
                submit.execute(mp3="C:/nao_existe.mp3")

            job = submit.execute(playlist="https://youtube.com/playlist?list=abc", llm_model="gemma")
            self.assertEqual(job.status, JobStatus.PENDING)

            worker = RunWorkerUseCase(
                job_repo=job_repo,
                track_repo=track_repo,
                preflight=FakePreflight(),
                downloader=FakeDownloader(mp3),
                store=FakeStore(root),
                pipeline=FakePipeline(),
            )
            done_job = worker.process_next()
            self.assertEqual(done_job.status, JobStatus.COMPLETED)

            tracks = track_repo.list_by_job(job.id)
            self.assertEqual(len(tracks), 1)
            dl = DownloadArtifactUseCase(track_repo, FakeStore(root))
            cifra_path = dl.execute(tracks[0].id, "cifra")
            self.assertTrue(cifra_path.is_file())

    def test_download_blocks_traversal_and_not_ready(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            track_repo = InMemoryTrackRepo()
            track = TrackResult(job_id="j1", playlist_name="p", track_id="t", title="t", source_path="s")
            track.out_cifra_path = str(root / "secret.txt")
            (root / "secret.txt").write_text("x", encoding="utf-8")
            track_repo.save(track)

            dl = DownloadArtifactUseCase(track_repo, FakeStore(root))
            with self.assertRaises(ArtifactNotReadyError):
                dl.execute(track.id, "drums")
            with self.assertRaises(LookupError):
                dl.execute(track.id, "cifra")
