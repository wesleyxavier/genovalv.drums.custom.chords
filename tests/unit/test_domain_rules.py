import unittest

from src.domain.cifra import build_deterministic_cifra, is_valid_llm_review
from src.domain.entities import Bar, DrumEvent, DrumPattern, LlmModel, LyricSegment, SourceType
from src.domain.exceptions import DomainValidationError
from src.domain.rhythm import build_bars_from_beats, classify_bar_steps, quantize_events_to_bars
from src.domain.submission import parse_submission


class TestDomainRules(unittest.TestCase):
    def test_parse_submission_url_and_qwen(self):
        st, ref, llm, lang = parse_submission(
            playlist="https://youtube.com/playlist?list=123",
            mp3=None,
            llm_model="qwen3.6",
            lang="en",
        )
        self.assertEqual(st, SourceType.PLAYLIST_URL)
        self.assertEqual(llm, LlmModel.QWEN36)
        self.assertEqual(lang, "en")
        self.assertIn("youtube.com", ref)

    def test_parse_submission_rejects_empty_and_bad_llm(self):
        with self.assertRaises(DomainValidationError):
            parse_submission(playlist=None, mp3=None)
        with self.assertRaises(DomainValidationError):
            parse_submission(playlist="https://x.com", mp3=None, llm_model="gpt4")

    def test_bars_quantize_and_classify(self):
        bars = build_bars_from_beats([0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5], duration=4.0, beats_per_bar=4)
        self.assertEqual(len(bars), 2)
        events = [
            DrumEvent(time=0.1, instrument="c"),
            DrumEvent(time=0.5, instrument="b"),
            DrumEvent(time=0.9, instrument="h"),
        ]
        grid = quantize_events_to_bars(events, bars, steps_per_bar=16)
        codes_cfg = [
            {"code": "S", "rule": {"type": "silence", "max_events": 0}},
            {"code": "L-cbh", "rule": {"type": "groove", "required": ["c", "b", "h"]}},
        ]
        self.assertEqual(classify_bar_steps(grid[1], codes_cfg), "L-cbh")
        self.assertEqual(classify_bar_steps(grid[2], codes_cfg), "S")

    def test_cifra_and_llm_validation(self):
        bars = [Bar(1, 0.0, 2.0), Bar(2, 2.0, 4.0)]
        patterns = [DrumPattern(1, "L-cbh"), DrumPattern(2, "V-cs")]
        segs = [LyricSegment(0.2, 1.8, "Primeira linha"), LyricSegment(2.1, 3.8, "Segunda linha")]
        cifra = build_deterministic_cifra("Musica Teste", 120.0, "4/4", segs, bars, patterns)
        self.assertIn("L-cbh", cifra)
        self.assertIn("V-cs", cifra)
        self.assertTrue(is_valid_llm_review(cifra, cifra.replace("Primeira", "Primeira!")))
        self.assertFalse(is_valid_llm_review(cifra, "# Musica Teste\nPrimeira linha\n"))
