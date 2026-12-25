import math
import shutil
import unittest
from pathlib import Path
from moodler import compile_patch
from tools.instrument import audition, settings


@unittest.skipUnless(shutil.which("cc"), "C compiler required")
class FormantTest(unittest.TestCase):
    def test_bandpass(self):
        code, meta = compile_patch(
            "band = formant(signal=gate, center=760, width=130)\noutput(band)")
        # A gate step excites the filter. Compare Fourier magnitudes after
        # compensating for the step's own frequency response.
        samples = audition(code, settings(meta["controls"], []), [55])[:4800]
        def response(hz):
            w = math.tau * hz / 48000
            x = sum(s * math.cos(w*i) for i, s in enumerate(samples))
            y = sum(s * math.sin(w*i) for i, s in enumerate(samples))
            return math.hypot(x, y) * 2 * math.sin(w/2)
        self.assertAlmostEqual(response(760), 1, delta=0.06)
        for hz in (380, 1520):
            self.assertLess(response(hz), 0.16)

    def test_choir(self):
        path = Path(__file__).resolve().parents[1] / "examples/starter/choir.mood"
        code, meta = compile_patch(path.read_text())
        for note in (43, 55, 67):
            samples = audition(code, settings(meta["controls"], []), [note])
            self.assertTrue(0.03 < max(map(abs, samples)) < 1)

    def test_articulation(self):
        path = Path(__file__).resolve().parents[1] / "examples/starter/choir.mood"
        code, meta = compile_patch(path.read_text())
        def attack(value):
            knobs = settings(meta["controls"], [f"Articulation={value}"])
            return audition(code, knobs, [55])[:4800]
        steady, soft, full = [attack(v) for v in (0, 0.25, 1)]
        def distance(a, b):
            return sum((x-y)**2 for x, y in zip(a, b))
        self.assertGreater(distance(steady, soft), 0.01)
        self.assertLess(distance(steady, soft), distance(steady, full))
