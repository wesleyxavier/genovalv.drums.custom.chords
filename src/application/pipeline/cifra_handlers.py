from __future__ import annotations

from pathlib import Path
from typing import Any

from src.application.ports import LlmReviewer
from src.domain.cifra import build_deterministic_cifra, is_valid_llm_review
from src.domain.entities import DrumPattern, LlmModel
from src.domain.rhythm import classify_bar_steps, quantize_events_to_bars

from .base import PipelineContext, PipelineHandler


class ClassifyDrumsHandler(PipelineHandler):
    step_name = "classify_drums"

    def _params(self, ctx: PipelineContext) -> dict[str, Any]:
        return {"codes": ctx.dictionary.get("codes", [])}

    def _required_outputs(self, ctx: PipelineContext) -> list[Path]:
        return [ctx.work_dir / "drums_patterns.json"]

    def _load_from_cache(self, ctx: PipelineContext) -> None:
        raw = ctx.store.load_json(ctx.work_dir / "drums_patterns.json", []) or []
        ctx.patterns = [DrumPattern(compasso=int(p["compasso"]), code=str(p["code"])) for p in raw]

    def _execute(self, ctx: PipelineContext) -> None:
        grid = quantize_events_to_bars(ctx.events, ctx.bars, steps_per_bar=16)
        codes_cfg = ctx.dictionary.get("codes") or []
        patterns = [
            DrumPattern(compasso=bar.compasso, code=classify_bar_steps(grid.get(bar.compasso, {}), codes_cfg))
            for bar in ctx.bars
        ]
        ctx.patterns = patterns
        payload = [{"compasso": p.compasso, "code": p.code} for p in patterns]
        ctx.store.save_json_atomic(ctx.work_dir / "drums_patterns.json", payload)


class MakeCifraHandler(PipelineHandler):
    step_name = "make_cifra"

    def __init__(self, llm_reviewer: LlmReviewer | None = None) -> None:
        super().__init__()
        self._llm = llm_reviewer

    def _params(self, ctx: PipelineContext) -> dict[str, Any]:
        return {"llm_model": ctx.llm_model.value}

    def _required_outputs(self, ctx: PipelineContext) -> list[Path]:
        return [ctx.out_dir / f"{ctx.track_id}-cifra.md"]

    def _load_from_cache(self, ctx: PipelineContext) -> None:
        ctx.out_cifra = ctx.out_dir / f"{ctx.track_id}-cifra.md"

    def _review_or_fallback(self, ctx: PipelineContext, deterministic_md: str) -> str:
        if self._llm is None or ctx.llm_model == LlmModel.NONE:
            return deterministic_md
        try:
            reviewed = self._llm.review(deterministic_md, ctx.llm_model)
            if is_valid_llm_review(deterministic_md, reviewed):
                return reviewed
            ctx.store.append_log(ctx.log_path, "[make_cifra] LLM review altered drum codes; using deterministic")
        except Exception as exc:
            ctx.store.append_log(ctx.log_path, f"[make_cifra] LLM unavailable ({exc}); using deterministic")
        return deterministic_md

    def _execute(self, ctx: PipelineContext) -> None:
        deterministic_md = build_deterministic_cifra(
            track_title=ctx.track_title,
            bpm=ctx.bpm or 120.0,
            formula="4/4",
            segments=ctx.segments,
            bars=ctx.bars,
            patterns=ctx.patterns,
        )
        final_md = self._review_or_fallback(ctx, deterministic_md)
        out_path = ctx.out_dir / f"{ctx.track_id}-cifra.md"
        ctx.store.save_text_atomic(out_path, final_md)
        ctx.out_cifra = out_path
