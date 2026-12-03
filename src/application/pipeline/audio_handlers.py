from __future__ import annotations

from pathlib import Path
from typing import Any

from src.application.ports import AudioSeparator, BeatTracker, DrumDetector, LyricsTranscriber
from src.domain.entities import Bar, DrumEvent, LyricSegment, LyricWord

from .base import PipelineContext, PipelineHandler


class SeparateVocalsHandler(PipelineHandler):
    step_name = "separate_vocals"
    max_retries = 1

    def __init__(self, separator: AudioSeparator) -> None:
        super().__init__()
        self._separator = separator

    def _params(self, ctx: PipelineContext) -> dict[str, Any]:
        return {"source": str(ctx.source_mp3), "bitrate": 320}

    def _required_outputs(self, ctx: PipelineContext) -> list[Path]:
        return [
            ctx.work_dir / "vocals.mp3",
            ctx.work_dir / "drums.mp3",
            ctx.work_dir / "no_drums.mp3",
            ctx.out_dir / f"{ctx.track_id}-drums.mp3",
            ctx.out_dir / f"{ctx.track_id}-no_drums.mp3",
        ]

    def _load_from_cache(self, ctx: PipelineContext) -> None:
        ctx.out_drums = ctx.out_dir / f"{ctx.track_id}-drums.mp3"
        ctx.out_no_drums = ctx.out_dir / f"{ctx.track_id}-no_drums.mp3"

    def _execute(self, ctx: PipelineContext) -> None:
        out_drums = ctx.out_dir / f"{ctx.track_id}-drums.mp3"
        out_no_drums = ctx.out_dir / f"{ctx.track_id}-no_drums.mp3"
        self._separator.separate(
            ctx.source_mp3,
            ctx.work_dir / "vocals.mp3",
            ctx.work_dir / "drums.mp3",
            ctx.work_dir / "no_drums.mp3",
            out_drums,
            out_no_drums,
        )
        ctx.out_drums = out_drums
        ctx.out_no_drums = out_no_drums


class TranscribeHandler(PipelineHandler):
    step_name = "transcribe"
    max_retries = 1

    def __init__(self, transcriber: LyricsTranscriber) -> None:
        super().__init__()
        self._transcriber = transcriber

    def _params(self, ctx: PipelineContext) -> dict[str, Any]:
        return {"lang": ctx.lang}

    def _required_outputs(self, ctx: PipelineContext) -> list[Path]:
        return [ctx.work_dir / "letra.json"]

    def _load_from_cache(self, ctx: PipelineContext) -> None:
        raw = ctx.store.load_json(ctx.work_dir / "letra.json", []) or []
        ctx.segments = [
            LyricSegment(
                start=float(s["start"]),
                end=float(s["end"]),
                text=str(s["text"]),
                words=tuple(
                    LyricWord(word=w["word"], start=float(w["start"]), end=float(w["end"]))
                    for w in s.get("words", [])
                ),
            )
            for s in raw
        ]

    def _execute(self, ctx: PipelineContext) -> None:
        segments = self._transcriber.transcribe(ctx.work_dir / "vocals.mp3", ctx.lang)
        ctx.segments = segments
        payload = [
            {
                "start": s.start,
                "end": s.end,
                "text": s.text,
                "words": [{"word": w.word, "start": w.start, "end": w.end} for w in s.words],
            }
            for s in segments
        ]
        ctx.store.save_json_atomic(ctx.work_dir / "letra.json", payload)


class TempoCompassoHandler(PipelineHandler):
    step_name = "tempo_compasso"

    def __init__(self, beat_tracker: BeatTracker) -> None:
        super().__init__()
        self._beat_tracker = beat_tracker

    def _params(self, ctx: PipelineContext) -> dict[str, Any]:
        return {"beats_per_bar": 4}

    def _required_outputs(self, ctx: PipelineContext) -> list[Path]:
        return [ctx.work_dir / "compassos.json"]

    def _load_from_cache(self, ctx: PipelineContext) -> None:
        raw = ctx.store.load_json(ctx.work_dir / "compassos.json", {}) or {}
        ctx.bpm = float(raw.get("bpm", 120.0))
        ctx.bars = [
            Bar(compasso=int(b["compasso"]), inicio=float(b["inicio"]), fim=float(b["fim"]))
            for b in raw.get("compassos", [])
        ]

    def _execute(self, ctx: PipelineContext) -> None:
        bpm, duration, bars = self._beat_tracker.analyze(ctx.work_dir / "drums.mp3", beats_per_bar=4)
        ctx.bpm = bpm
        ctx.bars = bars
        payload = {
            "bpm": round(bpm, 1),
            "formula": "4/4",
            "duration": round(duration, 2),
            "compassos": [{"compasso": b.compasso, "inicio": b.inicio, "fim": b.fim} for b in bars],
        }
        ctx.store.save_json_atomic(ctx.work_dir / "compassos.json", payload)


class DetectDrumsHandler(PipelineHandler):
    step_name = "detect_drums"

    def __init__(self, detector: DrumDetector) -> None:
        super().__init__()
        self._detector = detector

    def _params(self, ctx: PipelineContext) -> dict[str, Any]:
        return {"bands": ctx.dictionary.get("bands", {})}

    def _required_outputs(self, ctx: PipelineContext) -> list[Path]:
        return [ctx.work_dir / "drums_events.json"]

    def _load_from_cache(self, ctx: PipelineContext) -> None:
        raw = ctx.store.load_json(ctx.work_dir / "drums_events.json", []) or []
        ctx.events = [
            DrumEvent(time=float(e["time"]), instrument=str(e["instrument"]), intensity=float(e.get("intensity", 1.0)))
            for e in raw
        ]

    def _execute(self, ctx: PipelineContext) -> None:
        events = self._detector.detect(ctx.work_dir / "drums.mp3", ctx.dictionary)
        ctx.events = events
        payload = [{"time": e.time, "instrument": e.instrument, "intensity": e.intensity} for e in events]
        ctx.store.save_json_atomic(ctx.work_dir / "drums_events.json", payload)
