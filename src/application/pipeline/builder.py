from __future__ import annotations

from src.application.ports import (
    AudioSeparator,
    BeatTracker,
    DrumDetector,
    LlmReviewer,
    LyricsTranscriber,
)

from .audio_handlers import (
    DetectDrumsHandler,
    SeparateVocalsHandler,
    TempoCompassoHandler,
    TranscribeHandler,
)
from .base import PipelineHandler
from .cifra_handlers import ClassifyDrumsHandler, MakeCifraHandler


def build_default_pipeline(
    separator: AudioSeparator,
    transcriber: LyricsTranscriber,
    beat_tracker: BeatTracker,
    detector: DrumDetector,
    llm_reviewer: LlmReviewer | None,
) -> PipelineHandler:
    head = SeparateVocalsHandler(separator)
    head.set_next(TranscribeHandler(transcriber)).set_next(TempoCompassoHandler(beat_tracker)).set_next(
        DetectDrumsHandler(detector)
    ).set_next(ClassifyDrumsHandler()).set_next(MakeCifraHandler(llm_reviewer))
    return head
