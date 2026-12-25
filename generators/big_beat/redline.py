"""Prodigy influence. A snarling fifth riff and a double-kick answer."""
from muse.arrangement import generator
from muse.constraints import at, avoid, resolve_to
from muse.performance import Breakbeat, Hit, Kit, Effects, Performance
from muse.sections import Section, fragment, theme, invert
from muse.song import Song, Theme

score = generator(
    name="Redline", approach="arpeggio", center=7, shape=2,
    lead="xx..x.xx", bass="x..xx.x.", bass_part="driving", chord_every=1,
    harmony=(avoid("repeated chords"),), melody=(at(8, resolve_to("root")),),
)

shout = Section("Shout", bars=4, melody=fragment(theme, 3))
retort = Section("Retort", bars=4, shift=2, melody=invert(theme), add="...x...x")
stomp = Section("Stomp", bars=8, distortion=1.6, add="x.x.x.x.")
gap = Section("Bass solo", bars=2, keep="........")
siren = Section("Siren", bars=4, melody=fragment(theme, 2), add="xxxxxxxx")

song = Song(
    keys=("E", "F", "G", "A", "B"), chord_lengths=(1, 1, 2),
    theme=Theme(starts=(0, 1, 4), leap_at=3, leap=(3, 4, 5), endings=(0, 4)),
    rhythms=(score.lead, "x.xx...x", "xxx..xx.", "x..x.xx."),
    forms=((shout, retort, stomp, gap, siren), (stomp, retort, gap, shout, retort, siren),
           (shout, gap, shout, stomp, siren, retort)),
)

performance = Performance(
    tempo=(134, 144), modes=("phrygian", "minor", "harmonic_minor"),
    voices=("bullhorn.mood", "darksynth_bass_0"),
    borrow_basses=("goth_bass_2", "darksynth_bass_2"),
    octave_lift=False, mix_level=.8,
    drums=Breakbeat(mix=.75, sweep=146, hits=(
        Hit("kick", (0, 6, 16, 18, 28), 1),
        Hit("kick", (12,), .78, chance="phrase"),
        Hit("snare", (8, 24), .94),
        Hit("snare", (14, 26), .36),
        Hit("snare", (29, 30, 31), .4, every=4, ramp=.22),
        Hit("hat", (0, 4), .11, cycle=8),
        Hit("hat", (2,), .06, cycle=4, chance="late"),
    )),
    kit=Kit(snare="crack.mood"),
    effects=Effects(route="drums", patch="bus.mood", mix=.72),
)
