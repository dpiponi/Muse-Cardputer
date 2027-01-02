"""An uneasy, lyrical tape suite with a wavering tune and a low pedal."""
from muse.arrangement import generator
from muse.constraints import at, maximum_leap, resolve_to
from muse.performance import Effects, Pad, Performance, Swell
from muse.sections import Section, fragment, reverse, theme, transpose
from muse.song import Song, Theme

score = generator(
    name="Silvering", approach="melody", lead="x.xx.x..", bass="x...x...",
    chord_every=2, bass_part="root", center=9, shape=0,
    melody=(maximum_leap(7), at(8, resolve_to("root"))),
)
opening = Section("First reflection", bars=6, melody=fragment(theme, 5))
answer = Section("Other side", bars=8, melody=reverse(theme), shift=2)
gap = Section("Afterimage", bars=4, bass="off", attacks=2)
returning = Section("Return", bars=8, melody=transpose(theme, 2), add=".....x..")

source = Song(
    keys=("C", "D", "E", "F", "G"), chord_lengths=(2, 2, 1),
    theme=Theme(starts=(0, 2, 4), endings=(0, 2, 4), max_step=2, leap_at=5, leap=(3, 4)),
    rhythms=(score.lead, "xx..x.xx", "x..xx.x.", "xx.x..xx"),
    forms=((opening, answer, gap, returning), (answer, gap, opening, returning),
           (returning, opening, gap, answer, opening)),
)

performance = Performance(
    tempo=(68, 86), modes=("harmonic_minor", "minor", "dorian"),
    voices=("tape_tone.mood", "ambient_bass_1"),
    pad=Pad("../synthwave/afterglow.mood", level=.11, bars="xxxx..xx"),
    dynamics=Swell(10, 6, .76), gains=(.47, .17), octave_lift=False,
    effects=Effects(echo=1, loop_seconds=(3.2, 5.2), echo_mix=.52,
                    feedback=(.61, .75), damping=.24, reverb=1, reverb_mix=.36),
)
