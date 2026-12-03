import unittest

from src.domain.cifra import build_deterministic_cifra
from src.domain.entities import Bar, DrumPattern, LyricSegment, LyricWord


class TestCifraAlignment(unittest.TestCase):
    def test_aligns_code_horizontally_above_exact_word(self):
        bars = [Bar(1, 0.0, 2.0), Bar(2, 2.0, 4.0)]
        patterns = [DrumPattern(1, "L-cbh"), DrumPattern(2, "V-cs")]
        words = (
            LyricWord("Eu", 0.1, 0.5),
            LyricWord("canto", 0.6, 1.4),
            LyricWord("forte", 2.1, 2.9),
            LyricWord("agora", 3.0, 3.8),
        )
        segs = [LyricSegment(0.1, 3.8, "Eu canto forte agora", words=words)]
        cifra = build_deterministic_cifra("Teste", 120.0, "4/4", segs, bars, patterns)
        lines = cifra.splitlines()
        annot = lines[2]
        lyric = lines[3]
        self.assertEqual(lyric, "Eu canto forte agora")
        self.assertEqual(annot.index("L-cbh"), 0)
        self.assertEqual(annot.index("V-cs"), lyric.index("forte"))

    def test_does_not_repeat_unchanged_code_on_next_line(self):
        bars = [Bar(1, 0.0, 2.0), Bar(2, 2.0, 4.0)]
        patterns = [DrumPattern(1, "L-cbh"), DrumPattern(2, "L-cbh")]
        segs = [LyricSegment(0.1, 1.8, "Linha um"), LyricSegment(2.1, 3.8, "Linha dois")]
        cifra = build_deterministic_cifra("Teste", 120.0, "4/4", segs, bars, patterns)
        self.assertEqual(cifra.count("L-cbh"), 1)

    def test_fallback_without_words_places_at_col_zero(self):
        bars = [Bar(1, 0.0, 2.0)]
        patterns = [DrumPattern(1, "L-h")]
        segs = [LyricSegment(0.2, 1.5, "Sem timestamps de palavra")]
        cifra = build_deterministic_cifra("Teste", 120.0, "4/4", segs, bars, patterns)
        lines = cifra.splitlines()
        self.assertEqual(lines[2], "L-h")
        self.assertEqual(lines[3], "Sem timestamps de palavra")

    def test_wraps_long_segments_around_72_chars(self):
        bars = [Bar(1, 0.0, 8.0)]
        patterns = [DrumPattern(1, "L-cbh")]
        long_text = (
            "Esta frase é propositalmente muito longa para testar a quebra automática "
            "em torno de setenta e dois caracteres por linha na cifra final."
        )
        cifra = build_deterministic_cifra("Teste", 120.0, "4/4", [LyricSegment(0.1, 7.5, long_text)], bars, patterns)
        lyric_lines = [ln for ln in cifra.splitlines()[2:] if ln and "L-cbh" not in ln]
        self.assertGreaterEqual(len(lyric_lines), 2)
        self.assertTrue(all(len(ln) <= 72 for ln in lyric_lines))

    def test_marks_intro_pause_and_empty_lyrics(self):
        bars = [Bar(1, 0.0, 2.0), Bar(2, 2.0, 4.0), Bar(3, 4.0, 7.0), Bar(4, 7.0, 9.0)]
        patterns = [DrumPattern(1, "L-h"), DrumPattern(2, "L-cbh"), DrumPattern(3, "S"), DrumPattern(4, "V-cs")]
        segs = [LyricSegment(2.1, 3.8, "Verso um"), LyricSegment(7.1, 8.8, "Verso dois")]
        cifra = build_deterministic_cifra("Teste", 120.0, "4/4", segs, bars, patterns)
        self.assertIn("(Introdução)", cifra)
        self.assertIn("(Pausa)", cifra)

        empty_cifra = build_deterministic_cifra("Teste", 120.0, "4/4", [], bars, patterns)
        self.assertIn("_(Sem letra transcrita)_", empty_cifra)
