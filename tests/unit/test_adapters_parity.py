import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.infrastructure.adapters.drum_detector import FfmpegNumpyDrumDetector
from src.infrastructure.adapters.separator import DemucsSeparator


class TestAdaptersParity(unittest.TestCase):
    def test_separator_reuses_non_empty_preseparated_stems(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            input_mp3 = root / "song1.mp3"
            input_mp3.write_bytes(b"mp3")

            sep_dir = root / "separated" / "htdemucs" / "song1"
            sep_dir.mkdir(parents=True)
            (sep_dir / "vocals.mp3").write_bytes(b"vocals-data")
            (sep_dir / "drums.mp3").write_bytes(b"drums-data")
            (sep_dir / "no_drums.mp3").write_bytes(b"nodrums-data")

            vocals_out = root / "work" / "vocals.mp3"
            drums_out = root / "work" / "drums.mp3"
            no_drums_out = root / "work" / "no_drums.mp3"
            export_drums = root / "out" / "drums.mp3"
            export_no_drums = root / "out" / "no_drums.mp3"

            with patch("src.infrastructure.adapters.separator.subprocess.run") as mock_run:
                DemucsSeparator(model="htdemucs", bitrate=320).separate(
                    input_mp3, vocals_out, drums_out, no_drums_out, export_drums, export_no_drums
                )
                mock_run.assert_not_called()

            self.assertEqual(vocals_out.read_bytes(), b"vocals-data")
            self.assertEqual(export_drums.read_bytes(), b"drums-data")
            self.assertEqual(export_no_drums.read_bytes(), b"nodrums-data")

    def test_separator_ignores_empty_preseparated_stems(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            input_mp3 = root / "song2.mp3"
            input_mp3.write_bytes(b"mp3")

            sep_dir = root / "separated" / "htdemucs" / "song2"
            sep_dir.mkdir(parents=True)
            (sep_dir / "vocals.mp3").write_bytes(b"")
            (sep_dir / "drums.mp3").write_bytes(b"")
            (sep_dir / "no_drums.mp3").write_bytes(b"")

            def fake_run(cmd, **_kwargs):
                out_dir = Path(cmd[cmd.index("-o") + 1]) / "htdemucs" / "song2"
                out_dir.mkdir(parents=True, exist_ok=True)
                (out_dir / "vocals.mp3").write_bytes(b"v2")
                (out_dir / "drums.mp3").write_bytes(b"d2")
                (out_dir / "no_drums.mp3").write_bytes(b"nd2")

                class Proc:
                    returncode = 0
                    stderr = ""

                return Proc()

            with patch("src.infrastructure.adapters.separator.subprocess.run", side_effect=fake_run) as mock_run:
                DemucsSeparator().separate(
                    input_mp3,
                    root / "w" / "v.mp3",
                    root / "w" / "d.mp3",
                    root / "w" / "nd.mp3",
                    root / "o" / "d.mp3",
                    root / "o" / "nd.mp3",
                )
                mock_run.assert_called_once()

    def test_drum_detector_decay_ratio_distinguishes_h_ha_pa1_and_rc(self):
        detector = FfmpegNumpyDrumDetector()
        sr = 22050

        # Short dry hi-hat peak (fast decay) -> "h"
        short_energy = [0.0, 1.0, 0.1, 0.05, 0.0, 0.0]
        h_events = detector._pick_peaks(short_energy, peak=1.0, thr=0.3, sr=sr, inst="h")
        self.assertEqual([e.instrument for e in h_events], ["h"])

        # Sustained semi-open hi-hat peak (slow decay >= 0.58) -> "ha"
        sustained_energy = [0.0, 1.0, 0.85, 0.75, 0.65, 0.55, 0.0]
        ha_events = detector._pick_peaks(sustained_energy, peak=1.0, thr=0.3, sr=sr, inst="h")
        self.assertEqual([e.instrument for e in ha_events], ["ha"])

        # Dry crash pa1 (fast decay) -> kept as "pa1"; sustained low-intensity pa1 -> filtered
        pa1_dry = detector._pick_peaks([0.0, 0.9, 0.2, 0.1, 0.0], peak=1.0, thr=0.4, sr=sr, inst="pa1")
        self.assertEqual([e.instrument for e in pa1_dry], ["pa1"])
        pa1_wash = detector._pick_peaks([0.0, 0.6, 0.58, 0.55, 0.52, 0.50, 0.0], peak=1.0, thr=0.4, sr=sr, inst="pa1")
        self.assertEqual(pa1_wash, [])

        # Ride bell prominence: prominent vs masked by broadband wash
        rc_prominent = detector._pick_peaks(
            [0.0, 0.9, 0.4, 0.2, 0.0], peak=1.0, thr=0.3, sr=sr, inst="rc", high_energy=[0.0, 0.5, 0.2, 0.1, 0.0]
        )
        self.assertEqual([e.instrument for e in rc_prominent], ["rc"])
        rc_masked = detector._pick_peaks(
            [0.0, 0.9, 0.4, 0.2, 0.0], peak=1.0, thr=0.3, sr=sr, inst="rc", high_energy=[0.0, 1.2, 0.5, 0.3, 0.0]
        )
        self.assertEqual(rc_masked, [])
