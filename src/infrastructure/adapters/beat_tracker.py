from __future__ import annotations

from pathlib import Path

from src.domain.entities import Bar
from src.domain.rhythm import build_bars_from_beats


class LibrosaBeatTracker:
    def analyze(self, drums_mp3: Path, beats_per_bar: int = 4) -> tuple[float, float, list[Bar]]:
        import librosa
        import numpy as np

        y, sr = librosa.load(str(drums_mp3), sr=None)
        duration = float(librosa.get_duration(y=y, sr=sr))
        tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr, trim=False)
        bpm = float(np.asarray(tempo).flat[0]) if np.size(tempo) else 120.0
        beat_times = [float(t) for t in librosa.frames_to_time(beat_frames, sr=sr)]
        bars = build_bars_from_beats(beat_times, duration, beats_per_bar=beats_per_bar)
        return bpm, duration, bars
