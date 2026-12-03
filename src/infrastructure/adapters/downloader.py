from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

from src.domain.submission import sanitize_folder_name


class YtDlpDownloader:
    def __init__(self, downloads_root: Path, audio_quality: str = "320K") -> None:
        self._downloads_root = Path(downloads_root).resolve()
        self._quality = audio_quality

    def download(self, url: str) -> tuple[str, list[Path]]:
        ytdlp_bin = shutil.which("yt-dlp")
        if not ytdlp_bin:
            raise RuntimeError("'yt-dlp' não encontrado no PATH (instale na .venv).")

        self._downloads_root.mkdir(parents=True, exist_ok=True)
        proc = self._run_ytdlp(ytdlp_bin, url)
        return self._resolve_downloaded_playlist(url, (proc.stdout or "") + "\n" + (proc.stderr or ""))

    def _run_ytdlp(self, ytdlp_bin: str, url: str) -> subprocess.CompletedProcess[str]:
        out_tpl = str(self._downloads_root / "%(playlist_title,title)s" / "%(playlist_index)s - %(title)s.%(ext)s")
        cmd = [
            ytdlp_bin, "--yes-playlist", "-x",
            "--audio-format", "mp3", "--audio-quality", self._quality,
            "--no-keep-video", "-o", out_tpl, url,
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if proc.returncode != 0:
            raise RuntimeError(f"yt-dlp falhou (exit {proc.returncode}): {proc.stderr}")
        return proc

    def _resolve_downloaded_playlist(self, url: str, logs: str) -> tuple[str, list[Path]]:
        match = re.search(r"Downloading playlist:\s*(.+)", logs)
        if match:
            candidate = self._downloads_root / sanitize_folder_name(match.group(1).strip())
            mp3s = sorted(candidate.glob("*.mp3")) if candidate.is_dir() else []
            if mp3s:
                return candidate.name, mp3s

        dirs = [d for d in self._downloads_root.iterdir() if d.is_dir()]
        if dirs:
            latest = max(dirs, key=lambda d: d.stat().st_mtime)
            mp3s = sorted(latest.glob("*.mp3"))
            if mp3s:
                return latest.name, mp3s
        raise RuntimeError(f"Nenhum MP3 baixado para URL: {url}")
