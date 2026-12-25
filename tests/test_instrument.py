from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave

from moodler import Error, compile_patch
from generators.registry import patch_pools
from tools.song import load_score

ROOT = Path(__file__).resolve().parents[1]


class Instruments(unittest.TestCase):
    @unittest.skipUnless(shutil.which("cc"), "C compiler required")
    def test_accent_cycle(self):
        from tools.instrument import audition, settings
        code, meta = compile_patch(
            "beat = accent_cycle(trigger=gate, length=5, offset=0)\noutput(beat * gate)")
        samples = audition(code, settings(meta["controls"], []), [60] * 11)
        stride = (72 + 20) * 256  # audition note and rest
        for phase in (256, 70 * 256):
            self.assertEqual([i for i in range(11) if samples[i * stride + phase]], [0, 5, 10])

    def test_arithmetic(self):
        for expr in ("pitch / gate", "transpose(pitch)", "eval(pitch)"):
            with self.assertRaises(Error):
                compile_patch(f"output({expr})")

    @unittest.skipUnless(shutil.which("cc"), "C compiler required")
    def test_drum_audition(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("snare", "kick", "hat"):
                path = Path(tmp) / (name + ".wav")
                subprocess.run([sys.executable, ROOT / "tools/instrument.py", "--hit",
                                ROOT / "generators/kits" / f"relay_{name}.mood", "-o", path],
                               stdout=subprocess.PIPE, check=True)
                with wave.open(str(path)) as wav:
                    self.assertEqual(wav.getnframes(), 24000)
                    self.assertTrue(any(wav.readframes(256)))

    @unittest.skipUnless(shutil.which("cc"), "C compiler required")
    def test_local_patch(self):
        with tempfile.TemporaryDirectory() as tmp:
            def run(tool, *args, ok=True):
                result = subprocess.run([sys.executable, ROOT / f"tools/{tool}.py", *args],
                                        cwd=tmp, capture_output=True, text=True)
                self.assertEqual(result.returncode == 0, ok, result.stderr)
            patch = Path(tmp) / "My keys.mood"
            run("instrument", "--new", patch)
            run("instrument", "--new", patch, ok=False)
            run("instrument", patch, "--set", "Shine=2", ok=False)
            run("instrument", patch, "--set", "Shine=0.32")
            with wave.open(str(patch.with_suffix(".wav"))) as wav:
                self.assertEqual(wav.getframerate(), 48000)
                self.assertTrue(any(wav.readframes(wav.getnframes())))
            score = Path(tmp) / "song.py"
            run("song", "--new", score)
            score.write_text(score.read_text().replace("synthwave_lead_2", patch.name)
                             .replace("berlin_school_bass_2", patch.name))
            script = load_score(score)
            pools, _ = patch_pools(((script,) * 3,))
            lead, bass = pools[0][0]
            self.assertNotEqual(lead, bass)
            self.assertEqual(lead[0], patch.resolve())
            run("song", score, "--bars", "1")
            patch.write_text('title("Plain")\na = soft_saw(freq=pitch)\noutput(a * gate)\n')
            run("song", score, "--check")
