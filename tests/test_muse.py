"""Public Muse API and C export behavior."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import muse
from experiments.compact_c.rules import harmony, motion

@muse.music_rule
def melody(previous):
    note = choose((60, 62, 64))
    assert note != previous
    return note, note

@muse.music_rule
def unsupported_event(state):
    return state, 200

class MuseTests(unittest.TestCase):
    def test_music_model_and_performance(self):
        model = muse.compose(melody, 60)
        self.assertIsInstance(model, muse.MusicModel)
        self.assertGreater(model.state_count, 0)
        self.assertGreater(model.transition_count, 0)
        self.assertGreater(model.variety_bits_per_event(), 0)
        a, b = model.perform(42), model.perform(42)
        self.assertIsInstance(a, muse.Performance)
        self.assertEqual([next(a) for _ in range(64)], [next(b) for _ in range(64)])

    def test_future_requirements_are_atomic(self):
        performance = muse.compose(melody, 60).perform(9)
        performance.require(2, lambda state: state == 60)
        with self.assertRaises(ValueError):
            performance.require(1, lambda state: state == 60)
        self.assertTrue(performance.has_pending_requirements)
        self.assertGreater(performance.constraint_likelihood, 0)
        next(performance)
        self.assertEqual(next(performance), 60)
        self.assertFalse(performance.has_pending_requirements)

    def test_c_export_validates_events_and_prefix(self):
        model = muse.compose(melody, 60)
        with self.assertRaises(ValueError): model.export_c("not-valid")
        with self.assertRaises(ValueError): muse.compose(unsupported_event, 0).export_c("notes")

    @unittest.skipUnless(shutil.which("cc"), "C compiler not available")
    def test_c_export_preserves_seeded_event_sequences(self):
        # Baseline from the original C exporter. Chord IDs are events too.
        expected = [
            "2,1,2,4,1,2,4,2,4,1,3,0,2,4,1,2,1,4,3,0,1,4,1,4,3,0,2,4,1,2,4,2",
            "3,0,1,5,1,0,5,3,5,0,4,1,4,5,1,0,2,4,6,0,4,6,1,6,5,1,4,5,2,1,5,3",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "harmony.h").write_text(muse.compose(harmony, 0).export_c("harmony"))
            (directory / "motion.h").write_text(muse.compose(motion, 3).export_c("motion"))
            source = directory / "check.c"
            source.write_text(
                '#include <stdio.h>\n#include "harmony.h"\n#include "motion.h"\n'
                'int main(void) { harmony_stream a; motion_stream b; '
                'harmony_init(&a,83); motion_init(&b,83); '
                'for(int i=0;i<32;i++)printf("%u%s",harmony_next(&a),i==31?"\\n":","); '
                'for(int i=0;i<32;i++)printf("%u%s",motion_next(&b),i==31?"\\n":","); return 0; }\n'
            )
            binary = directory / "check"
            subprocess.run(["cc", "-std=c99", "-I", str(directory), str(source), "-o", str(binary)], check=True)
            actual = subprocess.check_output([str(binary)], text=True).splitlines()
            self.assertEqual(actual, expected)

if __name__ == "__main__":
    unittest.main()
