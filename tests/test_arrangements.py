"""The named scores are valid and compile into the compact C arrangement table."""
import unittest

from generators.registry import GENRES, c_header, scores
from muse.arrangement import euclidean, generator, rhythm_mask

class ArrangementTests(unittest.TestCase):
    def test_all_genres_have_three_named_scores(self):
        groups = scores()
        self.assertEqual(len(groups), len(GENRES))
        self.assertGreaterEqual(len(GENRES), 20)
        self.assertTrue(all(len(group) == 3 for group in groups))
        goth_index = next(i for i, (package, _) in enumerate(GENRES) if package == "retired.goth")
        self.assertEqual(groups[goth_index][0].name, "Dark drive")
        self.assertEqual(groups[goth_index][0].lead, "xx.xx.xx")
        self.assertIn('{"Dark drive",MOTIF,0xdb,0xdb,1,1,1,7,0xdb,0xdb,', c_header())

    def test_impossible_destination(self):
        from generators.registry import harmony_tables, check_path
        # The moving melody cannot go directly from chord zero to three.
        score = generator(name="No route", approach="melody", lead="x.......",
                          bass="x.......", chord_every=1, shape=0,
                          bass_part="root", center=7, require_chord={2: 3})
        with self.assertRaisesRegex(ValueError, "No route"):
            check_path(score, harmony_tables()["melody"])

    def test_melody_requirements(self):
        options = dict(name="Landing", approach="melody", lead=".x......",
                       bass="x.......", chord_every=1, shape=0,
                       bass_part="root", center=7)
        for goal in ({0: "root"}, {9: "third"}, {2: "seventh"}):
            with self.assertRaises(ValueError):
                generator(**options, require_note=goal)
        with self.assertRaises(ValueError):
            generator(**options, lead_variation="........", require_note={4: "root"})
        self.assertFalse(any(generator(**options, require_note={}).melody_goals))

    def test_readable_rules(self):
        from muse.constraints import at, avoid, chord, maximum_leap, prefer, require, resolve_to
        options = dict(name="Theme", approach="motif", lead="xxx.....",
                       bass="x.......", chord_every=2, shape=0,
                       bass_part="root", center=7)
        for rules in ((at(4, resolve_to("third")), at(4, resolve_to("root"))),
                      (avoid("repeated notes"), require("no repeated notes")),
                      (prefer("stepwise motion"), avoid("stepwise motion")),
                      (at(3, chord(1)),), (prefer("unknown"),)):
            with self.assertRaises(ValueError):
                generator(**options, melody=rules)
        with self.assertRaises(ValueError):
            generator(**options, harmony=(at(2, chord(2)),))
        with self.assertRaises(ValueError):
            maximum_leap(2)

    def test_counterpoint(self):
        from muse.arrangement import Counterpoint
        Counterpoint((("xxxxxxxx", "x---x-x."),))
        for reply in ("-xxxxxxx", "x.-.x...", "xxxxxxxx", "........", "x-", "xx.xx.zz"):
            with self.assertRaises(ValueError):
                Counterpoint((("xxxxxxxx", reply),))

    def test_euclidean_rhythms(self):
        self.assertEqual(euclidean(3), "x..x..x.")
        self.assertEqual(euclidean(5), "x.x.xx.x")  # a rotation of the common cinquillo
        self.assertEqual(euclidean(3, rotate=1), ".x..x..x")
        self.assertEqual(euclidean(0), "........")
        self.assertEqual(euclidean(8), "xxxxxxxx")
        for steps in range(1, 33):
            for pulses in range(steps + 1):
                pattern = euclidean(pulses, steps)
                self.assertEqual(len(pattern), steps)
                self.assertEqual(pattern.count("x"), pulses)
                # Every cyclic window of the same length has nearly the same density.
                for width in range(1, steps):
                    counts = [(pattern + pattern)[start:start + width].count("x")
                              for start in range(steps)]
                    self.assertLessEqual(max(counts) - min(counts), 1)
        for args in ((-1, 8), (9, 8), (1, 0), (1, 65)):
            with self.assertRaises(ValueError):
                euclidean(*args)

    def test_rhythms_and_validation(self):
        self.assertEqual(rhythm_mask("x......x"), 0x81)
        options = dict(name="Example", approach="motif", lead="x.......",
                       bass="x.......", chord_every=1, shape=0,
                       bass_part="root", center=7)
        for key, value in (("lead", "x-......"), ("bass", "x"),
                           ("approach", "unknown"), ("chord_every", 0),
                           ("shape", 4), ("center", 18), ("name", 'bad"name')):
            with self.subTest(key=key), self.assertRaises(ValueError):
                generator(**dict(options, **{key: value}))

if __name__ == "__main__":
    unittest.main()
