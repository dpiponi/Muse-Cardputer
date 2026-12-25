"""Exercise a first-time author's workflow away from generated build files."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave

from muse.song import WrittenTheme

ROOT = Path(__file__).resolve().parents[1]
COMMAND = [sys.executable, str(ROOT / "tools/song.py")]


class SongTests(unittest.TestCase):
    def test_voice_list(self):
        result = subprocess.check_output([*COMMAND, "--voices"], text=True)
        self.assertIn("synthwave_lead_2", result)
        self.assertIn("berlin_school_bass_2", result)

    def test_sections(self):
        from muse.sections import Section, theme, invert, transpose, fragment, reverse
        line = transpose(invert(reverse(fragment(theme, 3))), 4)
        self.assertEqual((line.order, line.direction, line.offset), ((2, 1, 0), -1, 8))
        for settings in (dict(bars=0), dict(shift=8), dict(picking="xxxx?xxx"), dict(drums="typo"),
                         dict(keep="x."), dict(melody="theme"), dict(distortion=0)):
            with self.assertRaises(ValueError):
                Section("Verse", **settings)

    def test_written_hook(self):
        first, rows = WrittenTheme((0, 2, 4, 5, 4, (2, 3), 1, 0)).routes()
        self.assertEqual(first, 1)
        self.assertEqual(rows[4], [12] * 8)
        self.assertEqual(rows[-1], [1] * 8)
        for invalid in ((0,), (8,) * 8, ((),) * 8):
            with self.assertRaises(ValueError):
                WrittenTheme(invalid).routes()

    @unittest.skipUnless(shutil.which("cc"), "C compiler required")
    def test_standalone_song(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "My first song.py"

            def run(*args, ok=True):
                result = subprocess.run([*COMMAND, path, *args], cwd=tmp,
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode == 0, ok, result.stderr)
                return result.stderr

            run("--new")
            original = path.read_text()
            run("--new", ok=False)
            self.assertEqual(path.read_text(), original)
            start = original.index("    theme=Theme(")
            end = original.index("    rhythms=", start)
            path.write_text(original[:start] +
                            "    theme=WrittenTheme((0, 2, 4, 5, 4, (2, 3), 1, 0)),\n" +
                            original[end:])
            run("--check")
            self.assertFalse(list(Path(tmp).glob("*.wav")))
            run("--bars", "1", "--seed", "47", "93")
            takes = []
            for seed in (47, 93):
                with wave.open(str(path.with_name(f"{path.stem}-{seed}.wav"))) as wav:
                    self.assertEqual((wav.getframerate(), wav.getnchannels()), (48000, 1))
                    samples = wav.readframes(wav.getnframes())
                    self.assertTrue(any(samples))
                    takes.append(samples)
            self.assertNotEqual(*takes)
            path.write_text(original.replace("synthwave_lead_2", "missing_lead_0"))
            self.assertIn("missing_lead_0", run("--check", ok=False))
            path.write_text("score = 42")
            self.assertIn("generator(", run("--check", ok=False))
