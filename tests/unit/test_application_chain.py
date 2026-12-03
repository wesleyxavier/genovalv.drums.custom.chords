import json
import tempfile
import unittest
from pathlib import Path

from src.application.pipeline import PipelineContext, build_default_pipeline
from src.domain.entities import Bar, DrumEvent, LlmModel, LyricSegment


class FakeArtifactStore:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.logs: list[str] = []

    def work_dir(self, playlist: str, track_id: str) -> Path:
        p = self.root / "work" / playlist / track_id
        p.mkdir(parents=True, exist_ok=True)
        return p

    def out_dir(self, playlist: str, track_id: str) -> Path:
        p = self.root / "out" / playlist / track_id
        p.mkdir(parents=True, exist_ok=True)
        return p

    def load_dictionary(self):
        return {"bands": {"b": {}}, "codes": [{"code": "L-cbh", "rule": {"type": "groove", "required": ["c", "b", "h"]}}]}

    def load_json(self, path: Path, default=None):
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default

    def save_json_atomic(self, path: Path, data) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data), encoding="utf-8")

    def save_text_atomic(self, path: Path, content: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def append_log(self, log_path: Path, message: str) -> None:
        self.logs.append(message)

    def list_mp3s_in_dir(self, directory: Path):
        return []

    def resolve_safe_output(self, file_path: str):
        return Path(file_path)

    def file_exists_nonempty(self, path: Path) -> bool:
        return path.exists() and path.stat().st_size > 0


class FlakySeparator:
    def __init__(self) -> None:
        self.calls = 0

    def separate(self, input_mp3, vocals_out, drums_out, no_drums_out, export_drums, export_no_drums):
        self.calls += 1
        if self.calls == 1:
            raise RuntimeError("transient error")
        for p in (vocals_out, drums_out, no_drums_out, export_drums, export_no_drums):
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b"mp3")


class FakeTranscriber:
    def transcribe(self, vocals_mp3, lang):
        return [LyricSegment(0.1, 1.5, "Aleluia")]


class FakeBeatTracker:
    def analyze(self, drums_mp3, beats_per_bar=4):
        return 120.0, 2.0, [Bar(1, 0.0, 2.0)]


class FakeDetector:
    def detect(self, drums_mp3, dictionary):
        return [DrumEvent(0.1, "c"), DrumEvent(0.2, "b"), DrumEvent(0.3, "h")]


class BrokenOrInvalidLlm:
    def __init__(self, mode: str) -> None:
        self.mode = mode

    def review(self, cifra_md: str, llm_model: LlmModel) -> str:
        if self.mode == "offline":
            raise ConnectionError("offline")
        return "# Sem codigos\nAleluia\n"


class TestPipelineChain(unittest.TestCase):
    def test_chain_executes_retries_and_falls_back_when_llm_offline(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = FakeArtifactStore(root)
            sep = FlakySeparator()
            pipeline = build_default_pipeline(
                separator=sep,
                transcriber=FakeTranscriber(),
                beat_tracker=FakeBeatTracker(),
                detector=FakeDetector(),
                llm_reviewer=BrokenOrInvalidLlm("offline"),
            )
            ctx = PipelineContext(
                playlist_name="culto",
                track_id="song1",
                track_title="Song 1",
                source_mp3=root / "song1.mp3",
                work_dir=store.work_dir("culto", "song1"),
                out_dir=store.out_dir("culto", "song1"),
                lang="pt",
                llm_model=LlmModel.QWEN36,
                force=False,
                store=store,
                dictionary=store.load_dictionary(),
            )
            res = pipeline.handle(ctx)
            self.assertEqual(sep.calls, 2)
            self.assertEqual(res.step_statuses["make_cifra"], "COMPLETED")
            self.assertIn("L-cbh", res.out_cifra.read_text(encoding="utf-8"))

            # Run again -> should hit cache for all steps
            res2 = pipeline.handle(
                PipelineContext(
                    playlist_name="culto",
                    track_id="song1",
                    track_title="Song 1",
                    source_mp3=root / "song1.mp3",
                    work_dir=store.work_dir("culto", "song1"),
                    out_dir=store.out_dir("culto", "song1"),
                    lang="pt",
                    llm_model=LlmModel.QWEN36,
                    force=False,
                    store=store,
                    dictionary=store.load_dictionary(),
                    manifest=store.load_json(store.work_dir("culto", "song1") / "manifest.json", {}),
                )
            )
            self.assertEqual(sep.calls, 2)
            self.assertEqual(res2.step_statuses["separate_vocals"], "CACHED")
            self.assertEqual(res2.step_statuses["make_cifra"], "CACHED")
