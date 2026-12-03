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
    _DECAY_FRAMES = 4
    _HA_DECAY_MIN = 0.58
    _PA1_DECAY_MAX = 0.65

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
        high_mask = (freqs >= 5000.0) & (freqs <= 15000.0)
        high_energy = specs[:, high_mask].mean(axis=1) if np.any(high_mask) else None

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
            events.extend(self._pick_peaks(energy, peak, thr, sr, str(inst), high_energy))
        return sorted(events, key=lambda e: e.time)

    def _decay_ratio(self, energy, idx: int) -> float:
        post = energy[idx + 1 : min(len(energy), idx + 1 + self._DECAY_FRAMES)]
        if len(post) == 0:
            return 0.0
        return float(sum(post) / len(post)) / (float(energy[idx]) + 1e-8)

    def _refine_instrument(self, inst: str, decay: float, intensity: float, bell_ratio: float) -> str | None:
        if inst in ("h", "ha"):
            return "ha" if decay >= self._HA_DECAY_MIN else "h"
        if inst == "pa1" and decay > self._PA1_DECAY_MAX and intensity < 0.8:
            return None
        if inst == "rc" and bell_ratio < 1.1:
            return None
        return inst

    def _pick_peaks(
        self, energy, peak: float, thr: float, sr: int, inst: str, high_energy=None
    ) -> list[DrumEvent]:
        out: list[DrumEvent] = []
        for i in range(1, len(energy) - 1):
            if not (energy[i] >= thr and energy[i] >= energy[i - 1] and energy[i] > energy[i + 1]):
                continue
            intensity = round(float(energy[i] / peak), 3)
            decay = self._decay_ratio(energy, i)
            bell_ratio = float(energy[i] / (high_energy[i] + 1e-8)) if high_energy is not None else 1.2
            refined = self._refine_instrument(inst, decay, intensity, bell_ratio)
            if refined is not None:
                out.append(DrumEvent(time=round((i * self._HOP) / sr, 3), instrument=refined, intensity=intensity))
        return out
