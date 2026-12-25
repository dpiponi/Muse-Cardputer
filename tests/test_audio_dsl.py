"""Author a rhythm, hit and effect in a temporary score outside Muse."""
from pathlib import Path
import array
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave

from moodler import Error, compile_patch
from muse.performance import Effects, Kit, Performance

ROOT = Path(__file__).resolve().parents[1]


class AudioDSL(unittest.TestCase):
    def test_delay_controls(self):
        for bad in (dict(ride=(.2,1)), dict(ride=(.3,)), dict(throws="oops"),
                    dict(loop_seconds=(1,25)), dict(loop_seconds=(2,1)),
                    dict(loop_seconds=(5,8), dotted=.5), dict(damping=1.1)):
            with self.assertRaises(ValueError):
                Effects(echo=1, **bad)
        with self.assertRaises(ValueError):
            Effects(throws="x.......")

    def test_patch_roles(self):
        with self.assertRaises(Error):
            compile_patch("output(input)")
        with self.assertRaises(Error):
            compile_patch("output(pitch)", effect=True)
        with self.assertRaises(ValueError):
            Effects(patch="radio.mood", echo=1, order=("echo",))
        with self.assertRaises(ValueError):
            Performance((100, 110), ("minor",)*3, "goth", drums="pattern", kit=Kit(steel="a.mood"))

    @unittest.skipUnless(shutil.which("cc"), "C compiler required")
    def test_module_creation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT/"moodler", root/"moodler")
            (root/"tools").mkdir()
            tool = root/"tools/module.py"
            shutil.copyfile(ROOT/"tools/module.py", tool)
            cmd = [sys.executable, tool, "my_filter"]
            subprocess.run(cmd + ["--new"], cwd=root, check=True, capture_output=True)
            self.assertNotEqual(subprocess.run(cmd + ["--new"], cwd=root, capture_output=True).returncode, 0)
            self.assertIn("my_filter(signal=0", subprocess.check_output(cmd, cwd=root, text=True))

    @unittest.skipUnless(shutil.which("cc"), "C compiler required")
    def test_substeps_and_effect(self):
        # A constant pulse makes timing and the effect gain directly measurable.
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder/"hit.mood").write_text("output(gate * 0.5)")
            (folder/"fx.mood").write_text("output(input * 0.25)")
            score = folder/"local.py"
            path = folder/"mix.wav"
            for part, position, level in (
                ('drums=Breakbeat(hits=(Hit("snare", (1,), 1),)), kit=Kit(snare="hit.mood")', 3000, .65),
                ('drums="pattern", kick=".x..............", kit=Kit(kick="hit.mood")', 6000, .62*.94),
                ('drums=FramePattern("........", ".x......"), kit=Kit(rim="hit.mood")', 12000, .48),
            ):
                score.write_text(f'''from examples.starter.first_song import score
from muse.performance import Performance, Effects, Kit, Hit, Breakbeat, FramePattern
performance = Performance(tempo=(120,120), modes=("minor",)*3, voices="goth",
    gains=(1e-8, 1e-8), {part}, effects=Effects(route="drums", patch="fx.mood"))
''')
                subprocess.run([sys.executable, ROOT/"tools/song.py", score, "--bars", "1", "-o", path],
                               check=True, cwd=folder, stdout=subprocess.PIPE)
                with wave.open(str(path)) as wav:
                    data = array.array("h", wav.readframes(wav.getnframes()))
                self.assertEqual(next(i for i, v in enumerate(data) if v), position)
                self.assertAlmostEqual(data[position], 30000*.5*.25*level, delta=2)
                self.assertEqual(data[position+256], 0)
