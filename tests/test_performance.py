"""Exercise the public build path with an extra genre and reordered scores."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from generators import registry
from muse.performance import Effects, Performance


class PerformanceTests(unittest.TestCase):
    def test_shared_voices(self):
        from experiments.cardputer_adv.prepare_instruments import borrowing
        from dataclasses import replace
        from types import SimpleNamespace
        from generators.ambient import night_ferry
        for names in ("film_lead_0", ("film_bass_1",), ("a.mood",)*2, ("a.mood",)*4):
            with self.assertRaises(ValueError):
                replace(night_ferry.performance, borrow_leads=names)
        perf = replace(night_ferry.performance, borrow_leads=("film_lead_0", "../film/cipher.mood"),
                       borrow_basses=("film_bass_0",))
        score = SimpleNamespace(performance=perf, __file__=night_ferry.__file__)
        for groups in [((score,)*3,), (*registry.scripts(), (score,)*3)]:
            pools, _ = registry.patch_pools(groups)
            row = borrowing(groups, pools)[-1]
            voices = [pools[i][slot % 3][slot // 3] for i, slot in row]
            self.assertEqual(voices, ["film_lead_0",
                (Path(score.__file__).resolve().parents[1]/"film/cipher.mood", "lead"), "film_bass_0"])

    def test_tape_range(self):
        from dataclasses import replace
        from generators.ambient.tape_garden import performance
        for bad in ((0, 4), (1, 25), (8, 4), (1,), (True, 5)):
            with self.assertRaises(ValueError):
                replace(performance, tape_seconds=bad)
        replace(performance, tape_seconds=(18.5, 18.5))

    def test_rack_and_drum_paths(self):
        from muse.performance import Groove
        for bad in (dict(order=("echo", "echo")), dict(order=("reverb",)),
                    dict(route="foo"), dict(feedback=(.8, .4)),
                    dict(route="bass", bass_drive=True), dict(mix=1.1)):
            with self.assertRaises(ValueError):
                Effects(echo=1, **bad)
        with self.assertRaises(ValueError):
            Groove(kick="x.......", kick_patch="kick.wav")

    def test_theme_paths(self):
        from muse.song import Theme
        with self.assertRaisesRegex(ValueError, "No theme"):
            Theme(starts=(0,), endings=(0,), leap_at=8, leap=(7,), max_step=1).routes()
        first, rows = Theme().routes()
        for row in rows:
            choices = [row[i] for i in range(8) if first & (1 << i)]
            self.assertTrue(all(choices))
            first = 0
            for mask in choices:
                first |= mask
        self.assertEqual(first, 0b10001)

    def test_figure_validation(self):
        from muse.song import Figures
        settings = dict(lines=((0,) * 8, (1,) * 8), keys=("A",),
                        rhythms=("x.x.x.x.",), bass=("x.......",), forms=("AABA",))
        Figures(**settings)
        for invalid in (dict(lines=((0,) * 8,) * 2), dict(keys=("H",)),
                        dict(forms=("AAA",)), dict(rhythms=("........",)),
                        dict(bars_per_part=0)):
            with self.assertRaises(ValueError):
                Figures(**{**settings, **invalid})

    def test_written_percussion(self):
        from muse.performance import FramePattern, Groove
        self.assertEqual(registry.repeated_mask("x......."), "0x1010101u")
        self.assertEqual(registry.repeated_mask("." * 31 + "o", "o"), "0x80000000u")
        for line in ("x", "x" * 24, "o.......", ".....?.."):
            with self.assertRaises(ValueError):
                Groove(kick=line)
        with self.assertRaises(ValueError):
            Groove(kick="x.......", soft_hat=1.5)
        with self.assertRaises(ValueError):
            FramePattern("x.......", "........x.......")
        with self.assertRaises(ValueError):
            FramePattern("x.......", "..x.....", lilt=2)

    def test_breakbeat_and_dynamics(self):
        from muse.performance import Breakbeat, Hit, Swell, Metal
        hit = Hit("hat", (31,), .2, chance="step")
        self.assertIn("0x80000000u", registry.compile_hits(Breakbeat((hit,))))
        self.assertEqual(registry.dynamics_curve(Swell(14, 2, .48)), "{112,16,0.48,0.52}")
        for invalid in (dict(cycle=0), dict(cycle=32, every=0), dict(chance="maybe"),
                        dict(rotate="song"), dict(ramp=.6)):
            with self.assertRaises(ValueError):
                Hit("snare", (0, 2), .4, **invalid)
        with self.assertRaises(ValueError):
            Hit("kick", (7,), .5, cycle=7)
        with self.assertRaises(ValueError):
            Metal(frequency=400, decay=1)
        with self.assertRaises(ValueError):
            Swell(4, 0, .4)

    def test_voice_leading(self):
        from muse.arrangement import VoiceWeights, BassCosts
        from generators.baroque import counter_melody, broken_chords
        for module, settings, marker in (
                (counter_melody, VoiceWeights(contrary=3.125), "3.125"),
                (broken_chords, BassCosts(parallel_perfect=217), "217")):
            lines = []
            with patch.object(module, "voice_leading", settings):
                registry.compile_voice_leading(module, lines, "example")
            self.assertIn(marker, lines[0])
        with self.assertRaises(ValueError):
            VoiceWeights(contrary=0)
        with self.assertRaises(ValueError):
            BassCosts(separation=7)

    def test_invalid_settings(self):
        base = dict(tempo=(90, 110), modes=("minor", "major", "dorian"), voices="goth")
        for options in (dict(tempo=(80, 70)), dict(modes=("minor",) * 2),
                        dict(voices=("bad", "bank")), dict(drums="unknown"),
                        dict(kick="x" * 16), dict(swing=100),
                        dict(chops="." * 15 + "r", effects=Effects(echo=.5))):
            with self.subTest(options=options), self.assertRaises(ValueError):
                Performance(**{**base, **options})
        with self.assertRaises(ValueError):
            Effects(chorus=.5, phaser=.5)

    def test_extra_genre(self):
        groups = list(registry.scripts())
        original = [(19, 2), (12, 0), (3, 1)]
        extra = [groups[g][v] for g, v in original]
        names = ("chops", "cipher", "loop")
        modules = {f"generators.remix.{name}": module for name, module in zip(names, extra)}
        with patch.dict(sys.modules, modules), patch.multiple(
                registry, GENRES=registry.GENRES + (("remix", names),),
                PROFILES=registry.PROFILES + (("Remix", 100),)):
            pools, choices = registry.patch_pools()
            for j, (g, v) in enumerate(original):
                pool, pair = choices[-1][j]
                folder = Path(extra[j].__file__).resolve().parent
                def resolve(names):
                    return tuple(((folder / name).resolve(), role) if name.endswith(".mood") else name
                                 for role, name in zip(("lead", "bass"), names))
                choices_for_pair = [resolve(extra[j].performance.voices)]
                choices_for_pair.extend(resolve(names) for names in extra[j].performance.other_pairs)
                if pair == -2:
                    self.assertEqual(pools[pool], choices_for_pair)
                else:
                    self.assertEqual(pools[pool][pair], choices_for_pair[0])
            self.assertIn("Remix", registry.c_header())
            self.assertIn("KIT_PATTERN", registry.playback_header())
            self.assertIn(str(len(groups)) + "};", registry.menu_header())

    def test_compiled_scores_follow_the_script(self):
        files = dict(registry.GENRES)["hip_hop"]
        reordered = tuple((g, files[::-1] if g == "hip_hop" else names)
                          for g, names in registry.GENRES)

        def compiled():
            pools, choices = registry.patch_pools()
            result = {}
            for group, row in zip(registry.scripts(), choices):
                for script, (pool, pair) in zip(group, row):
                    lines = []
                    phrase = registry.phrase(script, lines, "score")
                    voice = pools[pool] if pair < 0 else pools[pool][pair]
                    result[script.__name__] = (lines, phrase, voice,
                                               registry.playback(script, (0, 0)))
            return result

        before = compiled()
        with patch.object(registry, "GENRES", reordered):
            self.assertEqual(before, compiled())
