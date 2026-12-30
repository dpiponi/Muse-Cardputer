"""A slow suite with swelling tape keys and a marked return to the theme."""
from muse.arrangement import generator
from muse.performance import Effects, Groove, Kit, Pad, Performance, Swell
from muse.sections import Section, fragment, reverse, theme, transpose
from muse.song import Song, Theme

score = generator(
    name="Glass Atlas", approach="melody", lead="x...x...", bass="x...x...",
    chord_every=2, shape=0, bass_part="chord tones", center=10,
)
overture = Section("Overture", bars=4, drums="off", bass="off", attacks=3)
theme_section = Section("Horizon", bars=8)
interlude = Section("Interlude", bars=4, drums="kick", melody=reverse(fragment(theme, 4)))
returning = Section("Return", bars=8, melody=transpose(theme, 2), add="..x...x.")
coda = Section("Coda", bars=4, drums="off", bass="off", attacks=2, melody=fragment(theme, 2))

source = Song(
    keys=("D", "F", "G", "C"),
    chord_lengths=(2, 2, 1),
    theme=Theme(starts=(0, 2, 4), endings=(0, 2), max_step=2, leap_at=5, leap=(3, 4)),
    rhythms=(score.lead, "x..x..x.", "x.x...x."),
    forms=((overture, theme_section, interlude, returning, coda),
           (theme_section, overture, interlude, returning, coda),
           (returning, overture, theme_section, interlude, coda)),
)

performance = Performance(
    tempo=(72, 88), modes=("lydian", "major", "mixolydian"),
    voices=("tape_strings.mood", "ambient_bass_2"),
    pad=Pad("../synthwave/afterglow.mood", level=.092),
    dynamics=Swell(rise=16, fall=8, floor=.72),
    octave_lift=False,
    drums=Groove(kick="x.....x.", snare="....x...", hats="..o...x.", mix=.38),
    kit=Kit(snare="../../examples/drums/brush.mood"),
    effects=Effects(route="master", reverb=1, reverb_mix=.37),
)
