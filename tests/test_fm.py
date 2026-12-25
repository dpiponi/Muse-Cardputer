import math
from pathlib import Path
import shutil
import unittest

from moodler import compile_patch
from tools.build_fm import OUTPUT, generate
from tools.instrument import audition, settings

ROOT = Path(__file__).resolve().parents[1]


def operator(ratio=1, cents=0, fixed=0, mod=0, feedback=0):
    code, meta = compile_patch(
        f"op = fm(freq=pitch, ratio={ratio}, cents={cents}, fixed_hz={fixed}, "
        f"mod={mod}, feedback={feedback})\noutput(op)")
    return audition(code, settings(meta["controls"], []), [69])


class Lookup(unittest.TestCase):
    def test_current_table(self):
        self.assertEqual(OUTPUT.read_text(), generate())


@unittest.skipUnless(shutil.which("cc"), "C compiler required")
class FM(unittest.TestCase):
    def test_ratio_detune_and_fixed_override(self):
        for samples, hz in ((operator(2, 7), 880 * 2**(7/1200)),
                            (operator(3, -19, 1000), 1000)):
            error = max(abs(y - math.sin(math.tau * hz * i / 48000))
                        for i, y in enumerate(samples[:4096]))
            self.assertLess(error, 0.0005)

    def test_negative_offset_and_feedback(self):
        samples = operator(fixed=750, mod=-12.8, feedback=0.55)
        prev = last = 0
        for i, y in enumerate(samples[:4096]):
            expected = math.sin(math.tau*i/64 - 12.8 + 0.55*(prev+last)/2)
            self.assertAlmostEqual(expected, y, delta=0.00004)
            prev, last = last, y

    def test_reference_patches(self):
        for name, note in (("fm_piano", 64), ("fm_bass", 40)):
            code, meta = compile_patch((ROOT / "examples/starter" / (name+".mood")).read_text())
            for bound in ("minimum", "default", "maximum"):
                changes = [f"{c['label']}={c[bound]}" for c in meta["controls"]]
                samples = audition(code, settings(meta["controls"], changes), [note])
                self.assertTrue(0.1 < max(map(abs, samples)) < 0.8)
                self.assertLess(max(map(abs, samples[-256:])), 0.002)

    def test_strike_keeps_ringing(self):
        code, meta = compile_patch(
            "env = strike_env(trigger=gate, attack=0.005, decay=0.5)\noutput(env)")
        x = audition(code, settings(meta["controls"], []), [60], hold=0.01, tail=0.6)
        self.assertEqual(len(x), 29280)
        self.assertAlmostEqual(x[239], 1)
        self.assertAlmostEqual(x[239+24000], 0.001, delta=0.000002)
        self.assertGreater(x[480], 0.9)

    def test_more_timbres(self):
        for name in ("fm_bell", "fm_brass", "fm_marimba"):
            code, meta = compile_patch((ROOT / "examples/starter" / (name+".mood")).read_text())
            for bound in ("minimum", "default", "maximum"):
                changes = [f"{c['label']}={c[bound]}" for c in meta["controls"]]
                controls = settings(meta["controls"], changes)
                samples = audition(code, controls, [40, 64, 84], tail=0.1)
                for start in (0, 92*256, 184*256):
                    peak = max(map(abs, samples[start:start+72*256]))
                    self.assertTrue(0.12 < peak < 0.8, (name, bound, start, peak))
