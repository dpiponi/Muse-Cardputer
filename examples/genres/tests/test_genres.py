import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from examples.genres.styles import STYLES
from preview.render import make_score

class GenreTests(unittest.TestCase):
    def test_progressions_and_melodies(self):
        for name, style in STYLES.items():
            with self.subTest(genre=name):
                progression = style.progression(47)
                self.assertEqual(progression, style.progression(47))
                self.assertEqual(progression[0], 0)
                for a, b in zip(progression, progression[1:] + progression[:1]):
                    self.assertIn(b, style.moves[a])
                events, _ = make_score(47, 4, style)
                for event in events:
                    tick = event["tick"]
                    chord = progression[(tick // 8) % 4]
                    self.assertEqual(event["chord"], style.CHORD_NAMES[chord])
                    self.assertIn(event["melody_midi"], style.scale)
                    if tick % 8 in (0, 4):
                        self.assertIn(event["melody_midi"] % 12, style.CHORD_PCS[chord])
                    if tick % 8 == 7:
                        following = progression[((tick // 8) + 1) % 4]
                        self.assertIn(event["melody_midi"] % 12, style.CHORD_PCS[following])
                for a, b in zip(events, events[1:]):
                    self.assertTrue(0 < abs(a["melody_midi"] - b["melody_midi"]) <= style.leap)

if __name__ == "__main__": unittest.main()
