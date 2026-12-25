"""Reference behavior for Muse canons and musical rules."""
from itertools import islice
import unittest
from unittest.mock import patch

import muse
from examples.canon.vault import MINOR, CADENCES
from examples.canon.canon import player, SCALE, ARRIVALS


def observe(x):
    return x


@muse.music_rule
def rhythm(state):
    x = choose(range(100))
    parity = x % 2
    y = choose(range(2))
    assert observe(parity) <= y
    return state, 60+y


class MusicTests(unittest.TestCase):
    def test_merge(self):
        with patch(__name__+'.observe', wraps=observe) as calls:
            self.assertEqual(rhythm(0), {(0, 60): 50, (0, 61): 100})
            self.assertEqual(calls.call_count, 4)  # two parities x two choices
        m = muse.compose(rhythm, 0)
        self.assertEqual(m.transition_count, 4)
        self.assertAlmostEqual(m.starting_weights[m.events.index(61)], 2/3)

    def test_dependent_choices(self):
        @muse.music_rule
        def intervals(state):
            n = choose((1, 2, 3))
            assert n != 2
            k = choose(range(n))
            return state, 60+k
        self.assertEqual(intervals(0), {(0, 60): 2, (0, 61): 1, (0, 62): 1})

    def test_canons(self):
        for scale, times, states, edges, entropy, evidence in (
            (SCALE, ARRIVALS, 4169, 5832, .4721703339629234, 1.8946210215491138e-8),
            (MINOR, CADENCES, 5057, 6972, .499968144998884, 3.9506629447371864e-7),
        ):
            p = player(47, times, scale)
            m = p.model
            self.assertEqual((m.state_count, m.transition_count), (states, edges))
            self.assertAlmostEqual(m.variety_bits_per_event(), entropy, places=10)
            self.assertAlmostEqual(p.constraint_likelihood/evidence, 1., places=9)
            notes = list(islice(p, 10000))
            self.assertFalse(p.has_pending_requirements)
            for t in times:
                self.assertEqual({notes[t-1-k] % 12 for k in (0, 4, 8)}, {4, 7})
                self.assertEqual({notes[t-k] % 12 for k in (0, 4, 8)}, {2, 5, 9})
                self.assertEqual(notes[t-8] % 12, 2)
            for d in (4, 8):
                gaps = [a-b+3*d for a, b in zip(notes[d:], notes)]
                self.assertTrue(all(g >= 3 and g % 12 in (0, 3, 4, 7, 8, 9) for g in gaps))
                self.assertTrue(all(a != b or a % 12 not in (0, 7)
                                    for a, b in zip(gaps, gaps[1:])))
            self.assertIn('canon_next', m.export_c())

    def test_online(self):
        @muse.music_rule
        def step(i):
            return 1-i, 60+i
        p = muse.compose(step, 0).perform(3)
        first = next(p)
        p.require(2, lambda s: s == p.state)
        with self.assertRaises(ValueError):
            p.require(1, lambda s: s == p.state)
        self.assertEqual([next(p), next(p)], [121-first, first])
