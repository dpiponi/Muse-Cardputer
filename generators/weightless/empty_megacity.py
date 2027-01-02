"""Icy strings, isolated thuds and a bass that slides in and disappears."""
from generators.weightless import MINOR_PENTATONIC
from muse.arrangement import generator
from muse.performance import Breakbeat, Effects, Hit, Kit, Performance, Swell
from muse.sections import Section, fragment, reverse, theme
from muse.song import Song, Theme

score = generator(
    name="Empty Megacity", approach="motif", lead="x..x...x", bass="xxxxxxxx",
    chord_every=2, bass_part="root", center=9, shape=0, require_note={},
)
empty = Section("Empty streets", bars=8, attacks=2)
underpass = Section("Underpass", bars=6, melody=reverse(theme), attacks=3)
halt = Section("No signal", bars=3, keep="........", drums="off", bass="off")
mist = Section("After hours", bars=8, melody=fragment(theme, 5), shift=2)

source = Song(
    keys=("C", "D", "E", "F", "G"), chord_lengths=(2,),
    lead_pitch_classes=MINOR_PENTATONIC,
    theme=Theme(starts=(0, 1, 4), endings=(0, 2, 4), max_step=2, leap_at=3, leap=(5, 6)),
    rhythms=(score.lead, ".x...x.x", "x.x...x."),
    pulses=("r...............", "r...........r...", "..r.......r....."),
    forms=((empty, underpass, halt, mist), (underpass, halt, empty, mist, empty),
           (mist, empty, halt, underpass)),
)

performance = Performance(
    tempo=(130, 140), modes=("minor", "dorian", "minor"),
    voices=("ice_strings.mood", "sliding_sub.mood"),
    pulse_bass=True, octave_lift=False, gains=(.61, .39), mix_level=.81,
    dynamics=Swell(8, 6, .74),
    drums=Breakbeat(phrase_bars=2, sweep=64, mix=.51, hits=(
        Hit("kick", (0,), .8, chance="early"), Hit("kick", (22,), .68, chance="late"),
        Hit("snare", (16,), .68, chance="phrase"), Hit("snare", (26, 31), .44, chance="step"),
    )),
    kit=Kit(snare="../synth_prog/floor_tom.mood"),
    effects=Effects(route="master", echo=1, loop_seconds=(2.4, 3.8), echo_mix=.34,
                    feedback=(.45, .63), damping=.35, reverb=1, reverb_mix=.71, reverb_decay=.90),
)
