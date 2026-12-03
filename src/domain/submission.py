from __future__ import annotations

import json
import re

from .entities import LlmModel, SourceType
from .exceptions import DomainValidationError


def is_url(value: str | None) -> bool:
    return isinstance(value, str) and value.strip().startswith(("http://", "https://"))


def sanitize_folder_name(name: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*]', "_", (name or "").strip())
    return cleaned.strip(". ") or "default_playlist"


def normalize_bitrate(value: int | str | None) -> int:
    try:
        bitrate = int(value or 320)
    except (TypeError, ValueError):
        bitrate = 320
    return max(192, min(320, bitrate))


def _normalize_mp3_list(mp3: str | list[str] | None) -> list[str]:
    if isinstance(mp3, list):
        return [str(item).strip() for item in mp3 if str(item).strip()]
    if isinstance(mp3, str) and mp3.strip():
        return [mp3.strip()]
    return []


def parse_submission(
    playlist: str | None,
    mp3: str | list[str] | None,
    llm_model: str | None = "gemma",
    lang: str | None = "pt",
) -> tuple[SourceType, str, LlmModel, str]:
    playlist_clean = playlist.strip() if isinstance(playlist, str) else ""
    mp3_items = _normalize_mp3_list(mp3)

    if not playlist_clean and not mp3_items:
        raise DomainValidationError("Informe 'playlist' ou 'mp3'.")

    try:
        resolved_llm = LlmModel((llm_model or "gemma").strip().lower())
    except ValueError as exc:
        raise DomainValidationError(
            f"llm_model inválido: {llm_model!r}. Use: gemma, qwen3.6 ou none."
        ) from exc

    resolved_lang = (lang or "pt").strip() or "pt"
    if playlist_clean:
        source_type = SourceType.PLAYLIST_URL if is_url(playlist_clean) else SourceType.LOCAL_DIR
        payload = {"playlist": playlist_clean, "mp3": mp3_items}
        return source_type, json.dumps(payload, ensure_ascii=False), resolved_llm, resolved_lang

    payload = {"playlist": None, "mp3": mp3_items}
    return SourceType.MP3, json.dumps(payload, ensure_ascii=False), resolved_llm, resolved_lang
