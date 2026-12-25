"""Exercise the local preview entry points from the project root."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

@unittest.skipUnless(shutil.which("clang"), "clang not available")
class PreviewTests(unittest.TestCase):
    def test_examples_render_wav_and_score(self):
        examples = (
            ("synthwave", ["examples/synthwave/generate.py"]),
            ("goth", ["examples/goth/generate.py"]),
            ("darksynth", ["examples/genres/generate.py", "darksynth"]),
        )
        with tempfile.TemporaryDirectory() as tmp:
            for name, command in examples:
                with self.subTest(example=name):
                    output = Path(tmp) / (name + ".wav")
                    result = subprocess.run([sys.executable, *command, "--seed", "83", "--bars", "1", "-o", str(output)],
                                            cwd=ROOT, capture_output=True, text=True)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    with wave.open(str(output), "rb") as audio:
                        self.assertEqual((audio.getnchannels(), audio.getframerate()), (2, 48000))
                        self.assertGreater(audio.getnframes(), 48000)
                        self.assertTrue(any(audio.readframes(audio.getnframes())))
                    score = json.loads(output.with_suffix(".json").read_text())
                    self.assertEqual((score["seed"], score["bars"], len(score["notes"])), (83, 1, 8))

if __name__ == "__main__":
    unittest.main()
