from __future__ import annotations

import subprocess
import tempfile
import wave
from pathlib import Path
from typing import Any

from src.domain.entities import DrumEvent


class FfmpegNumpyDrumDetector:
    _SAMPLE_RATE = 22050
    _HOP = 512
    _WINDOW = 1024

    def detect(self, drums_mp3: Path, dictionary: dict[str, Any]) -> list[DrumEvent]:
        bands = dictionary.get("bands") or {}
        if not bands:
            return []
        samples, sr = self._decode_mono(drums_mp3)
        return self._extract_band_peaks(samples, sr, bands)

    def _decode_mono(self, drums_mp3: Path):
        import numpy as np

        with tempfile.TemporaryDirectory(prefix="drums_wav_") as tmp:
            wav_path = Path(tmp) / "drums.wav"
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(drums_mp3), "-ac", "1", "-ar", str(self._SAMPLE_RATE), str(wav_path)],
                check=True,
                capture_output=True,
            )
            with wave.open(str(wav_path), "rb") as wf:
                sr = wf.getframerate()
                raw = wf.readframes(wf.getnframes())
        return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0, sr

    def _extract_band_peaks(self, samples, sr: int, bands: dict[str, Any]) -> list[DrumEvent]:
        import numpy as np

        if len(samples) < self._WINDOW:
            return []
        freqs = np.fft.rfftfreq(self._WINDOW, d=1.0 / sr)
        windows = np.lib.stride_tricks.sliding_window_view(samples, self._WINDOW)[:: self._HOP]
        specs = np.abs(np.fft.rfft(windows * np.hanning(self._WINDOW), axis=1))

        events: list[DrumEvent] = []
        for inst, cfg in bands.items():
            mask = (freqs >= float(cfg["low_hz"])) & (freqs <= float(cfg["high_hz"]))
            if not np.any(mask):
                continue
            energy = specs[:, mask].mean(axis=1)
            peak = float(np.max(energy)) if np.size(energy) else 0.0
            if peak <= 0:
                continue
            thr = peak * float(cfg.get("threshold_rel", 0.25))
            events.extend(self._pick_peaks(energy, peak, thr, sr, str(inst)))
        return sorted(events, key=lambda e: e.time)

    def _pick_peaks(self, energy, peak: float, thr: float, sr: int, inst: str) -> list[DrumEvent]:
        return [
            DrumEvent(time=round((i * self._HOP) / sr, 3), instrument=inst, intensity=round(float(energy[i] / peak), 3))
            for i in range(1, len(energy) - 1)
            if energy[i] >= thr and energy[i] >= energy[i - 1] and energy[i] > energy[i + 1]
        ]
