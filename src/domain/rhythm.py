from __future__ import annotations

from typing import Any

from .entities import Bar, DrumEvent
from .exceptions import DomainValidationError


def _estimate_final_bar_end(beat_times: list[float], next_idx: int, duration: float) -> float:
    start = float(beat_times[-1])
    if len(beat_times) < 2:
        return max(float(duration), start)
    avg_beat = (beat_times[-1] - beat_times[0]) / (len(beat_times) - 1)
    est_end = beat_times[-1] + avg_beat * (next_idx - (len(beat_times) - 1))
    return min(float(duration), est_end) if duration > start else est_end


def build_bars_from_beats(
    beat_times: list[float], duration: float, beats_per_bar: int = 4
) -> list[Bar]:
    if beats_per_bar <= 0:
        raise DomainValidationError("beats_per_bar must be positive")
    if not beat_times:
        return []

    bars: list[Bar] = []
    total_beats = len(beat_times)
    for bar_num, idx in enumerate(range(0, total_beats, beats_per_bar), start=1):
        start = float(beat_times[idx])
        next_idx = idx + beats_per_bar
        end = (
            float(beat_times[next_idx])
            if next_idx < total_beats
            else _estimate_final_bar_end(beat_times, next_idx, duration)
        )
        bars.append(Bar(compasso=bar_num, inicio=round(start, 2), fim=round(max(end, start), 2)))
    return bars


def _find_matching_bar(event_time: float, bars: list[Bar]) -> Bar | None:
    for bar in bars:
        is_last = bar == bars[-1]
        if bar.inicio <= event_time < bar.fim or (is_last and bar.inicio <= event_time <= bar.fim):
            return bar
    return None


def quantize_events_to_bars(
    events: list[DrumEvent], bars: list[Bar], steps_per_bar: int = 16
) -> dict[int, dict[int, set[str]]]:
    grid: dict[int, dict[int, set[str]]] = {b.compasso: {} for b in bars}
    for event in events:
        bar = _find_matching_bar(event.time, bars)
        if bar is None:
            continue
        span = max(0.01, bar.fim - bar.inicio)
        raw_step = int(((event.time - bar.inicio) / span) * steps_per_bar)
        step = min(steps_per_bar - 1, max(0, raw_step))
        grid[bar.compasso].setdefault(step, set()).add(event.instrument)
    return grid


def _matches_sequence(step_map: dict[int, set[str]], sequence: list[str]) -> bool:
    seq_idx = 0
    for step in sorted(step_map.keys()):
        if sequence[seq_idx] in step_map[step]:
            seq_idx += 1
            if seq_idx == len(sequence):
                return True
    return False


def _rule_matches(
    rule: dict[str, Any], step_map: dict[int, set[str]], instruments: set[str], total_steps: int
) -> bool:
    rtype = rule.get("type")
    if rtype == "silence":
        return total_steps <= int(rule.get("max_events", 0))
    if rtype == "accent":
        req = set(rule.get("required") or [])
        return req.issubset(instruments) and total_steps <= int(rule.get("max_total_steps", 4))
    if rtype == "crescendo":
        req = set(rule.get("required") or [])
        return req.issubset(instruments) and total_steps >= int(rule.get("min_steps", 4))
    if rtype == "fill":
        seq = list(rule.get("sequence") or [])
        return bool(seq) and _matches_sequence(step_map, seq)
    if rtype == "groove":
        req = set(rule.get("required") or [])
        return req.issubset(instruments)
    return False


def classify_bar_steps(step_map: dict[int, set[str]], codes_cfg: list[dict[str, Any]]) -> str:
    instruments = {inst for insts in step_map.values() for inst in insts}
    total_steps = len(step_map)
    for entry in codes_cfg:
        code = str(entry.get("code", "")).strip()
        rule = entry.get("rule") or {}
        if _rule_matches(rule, step_map, instruments, total_steps):
            return code
    return "S" if total_steps == 0 else "L-h"
