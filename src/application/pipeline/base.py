from __future__ import annotations

import hashlib
import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from src.application.ports import ArtifactStore
from src.domain.entities import Bar, DrumEvent, DrumPattern, LlmModel, LyricSegment


def _param_hash(params: dict[str, Any]) -> str:
    raw = json.dumps(params, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


@dataclass
class PipelineContext:
    playlist_name: str
    track_id: str
    track_title: str
    source_mp3: Path
    work_dir: Path
    out_dir: Path
    lang: str
    llm_model: LlmModel
    force: bool
    store: ArtifactStore
    dictionary: dict[str, Any] = field(default_factory=dict)
    manifest: dict[str, Any] = field(default_factory=dict)
    step_statuses: dict[str, str] = field(default_factory=dict)
    bpm: float | None = None
    bars: list[Bar] = field(default_factory=list)
    segments: list[LyricSegment] = field(default_factory=list)
    events: list[DrumEvent] = field(default_factory=list)
    patterns: list[DrumPattern] = field(default_factory=list)
    out_cifra: Path | None = None
    out_drums: Path | None = None
    out_no_drums: Path | None = None
    log_path: Path | None = None


class PipelineHandler(ABC):
    step_name: str
    max_retries: int = 0

    def __init__(self) -> None:
        self._next: PipelineHandler | None = None

    def set_next(self, handler: PipelineHandler) -> PipelineHandler:
        self._next = handler
        return handler

    def handle(self, ctx: PipelineContext) -> PipelineContext:
        ctx.log_path = ctx.work_dir / "logs" / "pipeline.log"
        params_hash = _param_hash(self._params(ctx))

        if not ctx.force and self._is_cached(ctx, params_hash):
            self._load_from_cache(ctx)
            ctx.step_statuses[self.step_name] = "CACHED"
            ctx.store.append_log(ctx.log_path, f"[{self.step_name}] skipped (cache hit)")
        else:
            self._run_with_retries(ctx)
            ctx.manifest.setdefault("steps", {})[self.step_name] = {"params_hash": params_hash}
            ctx.store.save_json_atomic(ctx.work_dir / "manifest.json", ctx.manifest)
            ctx.step_statuses[self.step_name] = "COMPLETED"
            ctx.store.append_log(ctx.log_path, f"[{self.step_name}] completed")

        return self._next.handle(ctx) if self._next is not None else ctx

    def _run_with_retries(self, ctx: PipelineContext) -> None:
        last_exc: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                self._execute(ctx)
                return
            except Exception as exc:
                last_exc = exc
                ctx.store.append_log(ctx.log_path, f"[{self.step_name}] attempt {attempt + 1} failed: {exc}")
        ctx.step_statuses[self.step_name] = "FAILED"
        raise last_exc  # type: ignore[misc]

    def _params(self, ctx: PipelineContext) -> dict[str, Any]:
        return {}

    def _required_outputs(self, ctx: PipelineContext) -> list[Path]:
        return []

    def _is_cached(self, ctx: PipelineContext, params_hash: str) -> bool:
        entry = (ctx.manifest.get("steps") or {}).get(self.step_name)
        if not entry or entry.get("params_hash") != params_hash:
            return False
        outputs = self._required_outputs(ctx)
        return bool(outputs) and all(ctx.store.file_exists_nonempty(p) for p in outputs)

    def _load_from_cache(self, ctx: PipelineContext) -> None:
        return None

    @abstractmethod
    def _execute(self, ctx: PipelineContext) -> None: ...
