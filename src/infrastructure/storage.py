from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


class LocalPathValidator:
    def exists(self, path: str) -> bool:
        return Path(path).exists()

    def is_dir(self, path: str) -> bool:
        return Path(path).is_dir()

    def is_file(self, path: str) -> bool:
        return Path(path).is_file()


class LocalArtifactStore:
    def __init__(self, root_dir: Path) -> None:
        self._root = Path(root_dir).resolve()
        self._work_root = self._root / "work"
        self._out_root = (self._root / "out").resolve()
        self._dict_path = self._root / "config" / "dicionario.yaml"

    def work_dir(self, playlist: str, track_id: str) -> Path:
        p = self._work_root / playlist / track_id
        p.mkdir(parents=True, exist_ok=True)
        return p

    def out_dir(self, playlist: str, track_id: str) -> Path:
        p = self._out_root / playlist / track_id
        p.mkdir(parents=True, exist_ok=True)
        return p

    def load_dictionary(self) -> dict[str, Any]:
        if not self._dict_path.is_file():
            return {}
        try:
            import yaml
        except ImportError:
            return {}
        return yaml.safe_load(self._dict_path.read_text(encoding="utf-8")) or {}

    def load_json(self, path: Path, default: Any = None) -> Any:
        try:
            return json.loads(Path(path).read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            return default

    def save_json_atomic(self, path: Path, data: Any) -> None:
        self.save_text_atomic(path, json.dumps(data, indent=2, ensure_ascii=False))

    def save_text_atomic(self, path: Path, content: str) -> None:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_name(f"{target.name}.tmp")
        tmp.write_text(content, encoding="utf-8")
        os.replace(tmp, target)

    def append_log(self, log_path: Path, message: str) -> None:
        target = Path(log_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("a", encoding="utf-8") as fh:
            fh.write(message.rstrip() + "\n")

    def list_mp3s_in_dir(self, directory: Path) -> list[Path]:
        return sorted(Path(directory).glob("*.mp3"))

    def resolve_safe_output(self, file_path: str) -> Path | None:
        try:
            candidate = Path(file_path).resolve()
            candidate.relative_to(self._out_root)
            return candidate
        except (OSError, ValueError):
            return None

    def file_exists_nonempty(self, path: Path) -> bool:
        p = Path(path)
        return p.exists() and (p.stat().st_size > 0 if p.is_file() else any(p.iterdir()))
