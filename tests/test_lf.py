import shutil
import unittest
from pathlib import Path

from moodler import compile_patch
from tools.build_lf import OUTPUT, fft, generate, tables, BANKS
from tools.instrument import audition, settings


class LFTest(unittest.TestCase):
    def test_generated_banks(self):
        self.assertEqual(OUTPUT.read_text(), generate())
        rows = tables()
        for size, limit in BANKS:
            for _ in range(16):
                row = next(rows)
                self.assertEqual(len(row), size)
                self.assertLess(row[0], -18000)
                bins = fft(row)
                self.assertLess(abs(bins[0]), size * 0.5)
                self.assertLess(max(map(abs, bins[limit+1:-limit])), size * 0.5)

    @unittest.skipUnless(shutil.which("cc"), "C compiler required")
    def test_pitch_banks_and_effort(self):
        path = Path(__file__).resolve().parents[1] / "examples/starter/lf_choir.mood"
        code, meta = compile_patch(path.read_text())
        results = []
        for effort in (0, 0.55, 1):
            controls = settings(meta["controls"], [f"Effort={effort}"])
            samples = audition(code, controls, [30, 55, 77, 90])
            self.assertTrue(0.01 < max(map(abs, samples)) < 1)
            results.append(samples)
        self.assertNotEqual(results[0], results[1])
        self.assertNotEqual(results[1], results[2])


@unittest.skipUnless(shutil.which("cc"), "C compiler required")
class VoiceControls(unittest.TestCase):
    def test_phrase_pitch(self):
        # The audition tool inserts 20 blocks of silence between attacks.
        boundary = (72 + 20) * 256
        for gap in (80, 140):
            code, meta = compile_patch(
                f"p = phrase_pitch(freq=pitch, gate=gate, glide_ms=10, gap_ms={gap})\noutput(p)")
            data = audition(code, settings(meta["controls"], []), [72, 60])
            self.assertAlmostEqual(data[0], 0.1)
            self.assertAlmostEqual(data[boundary-1], 0.1)
            if gap == 80:
                self.assertEqual(data[boundary], 0)
            else:
                self.assertGreater(data[boundary], 0.09)
                self.assertLess(data[boundary+2400], 0.001)

    def test_sweep_wrap(self):
        code, meta = compile_patch(
            "v = sweep4(rate=3.75, start=0.25, a=0, b=1, c=2, d=3)\noutput(v)")
        data = audition(code, settings(meta["controls"], []), [60])
        for i, value in enumerate((1, 2, 3, 0, 1)):
            self.assertAlmostEqual(data[3200*i], value, places=4)
