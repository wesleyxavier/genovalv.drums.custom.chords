from __future__ import annotations

import re

from .entities import Bar, DrumPattern, LyricSegment

KNOWN_DRUM_CODES: tuple[str, ...] = (
    "S",
    "L-h",
    "L-abh",
    "L-cbh",
    "L-cbha",
    "L-cbrc",
    "CR-cs",
    "V-cs",
    "V-ct1s",
    "BQ-bpa1",
)

DRUM_CODE_REGEX = re.compile(
    r"\b(?:S|L-cbha|L-cbrc|L-abh|L-cbh|L-h|CR-cs|V-ct1s|V-cs|BQ-bpa1)\b"
)


def find_bar_for_time(t: float, bars: list[Bar]) -> int:
    if not bars:
        return 1
    for bar in bars:
        if bar.inicio <= t < bar.fim:
            return bar.compasso
    return bars[0].compasso if t < bars[0].inicio else bars[-1].compasso


def build_deterministic_cifra(
    track_title: str,
    bpm: float,
    formula: str,
    segments: list[LyricSegment],
    bars: list[Bar],
    patterns: list[DrumPattern],
) -> str:
    pattern_by_bar = {p.compasso: p.code for p in patterns}
    lines = [f"# {track_title} | BPM {bpm:.1f} | {formula}", ""]
    last_code: str | None = None

    for seg in segments:
        code = pattern_by_bar.get(find_bar_for_time(seg.start, bars), "S")
        if code != last_code:
            lines.append(code)
            last_code = code
        lines.append(seg.text)

    if not segments and patterns:
        lines.append(" ".join(p.code for p in patterns))

    return "\n".join(lines).strip() + "\n"


def extract_drum_codes(text: str) -> list[str]:
    return DRUM_CODE_REGEX.findall(text or "")


def is_valid_llm_review(original_cifra: str, reviewed_cifra: str) -> bool:
    if not reviewed_cifra or not reviewed_cifra.strip():
        return False
    return len(extract_drum_codes(reviewed_cifra)) >= len(extract_drum_codes(original_cifra))
