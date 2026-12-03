from __future__ import annotations

from pathlib import Path

from src.domain.entities import LyricSegment, LyricWord


class WhisperTranscriber:
    def __init__(self, model_name: str = "large-v3") -> None:
        self._model_name = model_name

    def transcribe(self, vocals_mp3: Path, lang: str) -> list[LyricSegment]:
        import torch
        from faster_whisper import WhisperModel

        device = "cuda" if torch.cuda.is_available() else "cpu"
        compute_type = "float16" if device == "cuda" else "int8"
        model = WhisperModel(self._model_name, device=device, compute_type=compute_type)
        segments, _ = model.transcribe(str(vocals_mp3), language=lang or None, vad_filter=True, word_timestamps=True)
        return [self._to_segment(seg) for seg in segments if (seg.text or "").strip()]

    def _to_segment(self, seg) -> LyricSegment:
        words = tuple(
            LyricWord(word=(w.word or "").strip(), start=round(float(w.start), 2), end=round(float(w.end), 2))
            for w in (getattr(seg, "words", None) or [])
            if (w.word or "").strip()
        )
        return LyricSegment(
            start=round(float(seg.start), 2),
            end=round(float(seg.end), 2),
            text=(seg.text or "").strip(),
            words=words,
        )
