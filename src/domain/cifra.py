from __future__ import annotations

import re

from .entities import Bar, DrumPattern, LyricSegment, LyricWord

KNOWN_DRUM_CODES: tuple[str, ...] = (
    "S", "L-h", "L-abh", "L-cbh", "L-cbha", "L-cbrc", "CR-cs", "V-cs", "V-ct1s", "BQ-bpa1",
)
DRUM_CODE_REGEX = re.compile(
    r"\b(?:S|L-cbha|L-cbrc|L-abh|L-cbh|L-h|CR-cs|V-ct1s|V-cs|BQ-bpa1)\b"
)
_MAX_CHARS = 72
_PAUSE_GAP_SEC = 2.0


def find_bar_for_time(t: float, bars: list[Bar]) -> int:
    for bar in bars:
        if bar.inicio <= t < bar.fim:
            return bar.compasso
    return 1 if not bars else (bars[0].compasso if t < bars[0].inicio else bars[-1].compasso)


def _wrap_text(text: str, max_chars: int = _MAX_CHARS) -> list[str]:
    chunks: list[str] = []
    cur = ""
    for clause in re.split(r"(?<=[,.;!?])\s+", text):
        if not clause.strip():
            continue
        if len(clause) <= max_chars and (not cur or len(cur) + 1 + len(clause) <= max_chars):
            cur = f"{cur} {clause}".strip()
            continue
        if cur:
            chunks.append(cur)
            cur = ""
        for word in clause.split():
            if cur and len(cur) + 1 + len(word) > max_chars:
                chunks.append(cur)
                cur = word
            else:
                cur = f"{cur} {word}".strip()
    if cur:
        chunks.append(cur)
    return chunks


def _split_long_segment(seg: LyricSegment, max_chars: int = _MAX_CHARS) -> list[LyricSegment]:
    text = seg.text.strip()
    if not text:
        return []
    start, end = float(seg.start), max(float(seg.start) + 0.1, float(seg.end))
    if len(text) <= max_chars:
        return [LyricSegment(start=start, end=end, text=text, words=seg.words)]
    chunks = _wrap_text(text, max_chars)
    total_chars = sum(len(c) for c in chunks) or 1
    dur, cursor, w_idx, out = end - start, start, 0, []
    for i, chunk in enumerate(chunks):
        n_words = len(chunk.split())
        c_words = seg.words[w_idx : w_idx + n_words] if seg.words else ()
        w_idx += n_words
        c_start = c_words[0].start if c_words else cursor
        c_end = c_words[-1].end if c_words else (end if i == len(chunks) - 1 else cursor + dur * (len(chunk) / total_chars))
        out.append(LyricSegment(round(c_start, 2), round(max(c_start + 0.1, c_end), 2), chunk, c_words))
        cursor = c_end
    return out


def _word_col_map(text: str, words: tuple[LyricWord, ...]) -> list[tuple[LyricWord, int]]:
    mapped, pos, lower = [], 0, text.lower()
    for w in words:
        tok = w.word.strip()
        if not tok:
            continue
        idx = lower.find(tok.lower(), pos)
        col = idx if idx != -1 else pos
        mapped.append((w, col))
        pos = col + len(tok)
    return mapped


def _resolve_col(ev_start: float, seg: LyricSegment, word_cols: list[tuple[LyricWord, int]]) -> int:
    if word_cols:
        target = next((col for w, col in word_cols if w.end > ev_start), None)
        return target if target is not None else min(word_cols, key=lambda x: abs(x[0].start - ev_start))[1]
    if ev_start <= seg.start + 0.25:
        return 0
    rel = max(0.0, min(0.92, (ev_start - seg.start) / max(0.1, seg.end - seg.start)))
    raw = int(round(rel * len(seg.text)))
    starts = [m.start() for m in re.finditer(r"\S+", seg.text)]
    return min(starts, key=lambda s: abs(s - raw)) if starts else raw


def _build_annotation_line(
    seg: LyricSegment, timeline: list[tuple[float, float, str]], last_code: str | None
) -> tuple[str | None, str | None]:
    overlapping = [(s, e, c) for s, e, c in timeline if e > seg.start and s < seg.end]
    if not overlapping and timeline:
        overlapping = [min(timeline, key=lambda x: abs(x[0] - seg.start))]
    distinct: list[tuple[float, str]] = []
    for s, _, code in overlapping:
        if not distinct or distinct[-1][1] != code:
            distinct.append((s, code))
    if not distinct:
        return None, last_code
    new_last = distinct[-1][1]
    if distinct[0][1] == last_code:
        distinct = distinct[1:]
    if not distinct:
        return None, new_last

    word_cols = _word_col_map(seg.text, seg.words)
    placements: list[tuple[int, str]] = []
    for ev_start, code in distinct:
        col = _resolve_col(ev_start, seg, word_cols)
        if placements:
            col = max(col, placements[-1][0] + len(placements[-1][1]) + 2)
        placements.append((col, code))
    chars = [" "] * max(len(seg.text), placements[-1][0] + len(placements[-1][1]))
    for col, code in placements:
        chars[col : col + len(code)] = list(code)
    return "".join(chars).rstrip(), new_last


def _codes_in_window(timeline: list[tuple[float, float, str]], start: float, end: float) -> list[str]:
    codes: list[str] = []
    for s, e, code in timeline:
        if e > start and s < end and (not codes or codes[-1] != code):
            codes.append(code)
    return codes


def build_deterministic_cifra(
    track_title: str, bpm: float, formula: str,
    segments: list[LyricSegment], bars: list[Bar], patterns: list[DrumPattern],
) -> str:
    p_map = {p.compasso: p.code for p in patterns}
    timeline = [(b.inicio, b.fim, p_map.get(b.compasso, "S")) for b in bars]
    lines = [f"# {track_title} | BPM {bpm:.1f} | {formula}", ""]
    if not segments:
        if patterns:
            lines.append(" ".join(p.code for p in patterns))
        lines.append("_(Sem letra transcrita)_")
        return "\n".join(lines).strip() + "\n"

    last_code: str | None = None
    intro = _codes_in_window(timeline, 0.0, segments[0].start)
    if intro and timeline and timeline[0][1] <= segments[0].start:
        lines.extend(["  ".join(intro), "(Introdução)", ""])
        last_code = intro[-1]

    prev_end: float | None = None
    for seg in segments:
        if prev_end is not None and seg.start - prev_end >= _PAUSE_GAP_SEC:
            gap_codes = _codes_in_window(timeline, prev_end, seg.start)
            if gap_codes:
                lines.extend(["  ".join(gap_codes), "(Pausa)", ""])
                last_code = gap_codes[-1]
        for sub in _split_long_segment(seg):
            annot, last_code = _build_annotation_line(sub, timeline, last_code)
            if annot:
                lines.append(annot)
            lines.append(sub.text)
        prev_end = max(prev_end or 0.0, seg.end)
    return "\n".join(lines).strip() + "\n"


def extract_drum_codes(text: str) -> list[str]:
    return DRUM_CODE_REGEX.findall(text or "")


def is_valid_llm_review(original_cifra: str, reviewed_cifra: str) -> bool:
    if not reviewed_cifra or not reviewed_cifra.strip():
        return False
    return len(extract_drum_codes(reviewed_cifra)) >= len(extract_drum_codes(original_cifra))
