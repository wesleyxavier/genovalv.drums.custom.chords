from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from src.domain.submission import normalize_bitrate


def _is_non_empty(path: Path) -> bool:
    return path.is_file() and path.stat().st_size > 0


class DemucsSeparator:
    def __init__(self, model: str = "htdemucs", bitrate: int = 320) -> None:
        self._model = model
        self._bitrate = normalize_bitrate(bitrate)

    def separate(
        self,
        input_mp3: Path,
        vocals_out: Path,
        drums_out: Path,
        no_drums_out: Path,
        export_drums: Path,
        export_no_drums: Path,
    ) -> None:
        for dst in (vocals_out, drums_out, no_drums_out, export_drums, export_no_drums):
            dst.parent.mkdir(parents=True, exist_ok=True)

        pre_dir = input_mp3.parent / "separated" / self._model / input_mp3.stem
        pre_vocals = pre_dir / "vocals.mp3"
        pre_drums = pre_dir / "drums.mp3"
        pre_no_drums = pre_dir / "no_drums.mp3"

        if _is_non_empty(pre_vocals) and _is_non_empty(pre_drums) and _is_non_empty(pre_no_drums):
            shutil.copy2(pre_vocals, vocals_out)
            shutil.copy2(pre_drums, drums_out)
            shutil.copy2(pre_no_drums, no_drums_out)
        else:
            with tempfile.TemporaryDirectory(prefix="demucs_") as tmp:
                base = self._run_demucs(input_mp3, Path(tmp))
                shutil.copy2(pre_vocals if _is_non_empty(pre_vocals) else base / "vocals.mp3", vocals_out)
                shutil.copy2(pre_drums if _is_non_empty(pre_drums) else base / "drums.mp3", drums_out)
                if _is_non_empty(pre_no_drums):
                    shutil.copy2(pre_no_drums, no_drums_out)
                else:
                    self._write_no_drums(base, no_drums_out)

        shutil.copy2(drums_out, export_drums)
        shutil.copy2(no_drums_out, export_no_drums)

    def _run_demucs(self, input_mp3: Path, tmp_out: Path) -> Path:
        cmd = [
            sys.executable, "-m", "demucs.separate",
            "-n", self._model, "--mp3", "--mp3-bitrate", str(self._bitrate),
            "-o", str(tmp_out), str(input_mp3),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if proc.returncode != 0:
            raise RuntimeError(f"Demucs falhou: {proc.stderr}")
        drums_file = next(tmp_out.rglob("drums.mp3"), None)
        if drums_file is None:
            raise RuntimeError("Demucs não gerou stems esperados.")
        return drums_file.parent

    def _write_no_drums(self, base: Path, dest: Path) -> None:
        if _is_non_empty(base / "no_drums.mp3"):
            shutil.copy2(base / "no_drums.mp3", dest)
            return
        sources = [base / name for name in ("bass.mp3", "other.mp3", "vocals.mp3") if _is_non_empty(base / name)]
        cmd = ["ffmpeg", "-y"]
        for src in sources:
            cmd.extend(["-i", str(src)])
        cmd.extend([
            "-filter_complex", f"amix=inputs={len(sources)}:duration=longest:normalize=0",
            "-codec:a", "libmp3lame", "-b:a", f"{self._bitrate}k", str(dest),
        ])
        subprocess.run(cmd, check=True, capture_output=True)
