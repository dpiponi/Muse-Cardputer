"""A slow panorama. Let held notes return on tape over a different chord."""
from muse.arrangement import generator
from muse.constraints import at, prefer, resolve_to
from muse.performance import Effects, Pad, Performance, Swell
from muse.song import Figures

score = generator(
    name="Open melody", approach="melody", lead="x..x..x.", bass="x...x...",
    chord_every=2, shape=0, bass_part="root", center=7,
    harmony=(prefer("descending fifths"),),
    melody=(at(4, resolve_to("third")), at(8, resolve_to("root"))),
)


def contour(bar, step, call):
    if bar % 8 >= 4:
        return call[7 - step] + 2
    return call[step] - (2 if bar % 4 == 1 else 0)


def entries(bar):
    # Across four bars, sing, linger, hold for three beats, then breathe.
    return ("xxxxxxxx", "x-xx.xxx", "x-----..", "........")[bar % 4]


figures = Figures(
    lines=((0, 2, 4, 3, 1, 0, -1, 0), (4, 3, 1, 0, 2, 3, 5, 4),
           (2, 0, 1, 4, 3, 2, 1, 0), (0, 3, 1, 2, 5, 4, 2, 3),
           (3, 2, 0, -1, 0, 4, 3, 1), (1, 4, 2, 1, 3, 0, -2, 0)),
    keys=("A", "C", "D", "E", "G"),
    rhythms=(score.lead, "x.x..x.x", "x...xx.x", "x.xx.x..", "x..xx..x"),
    bass=(score.bass, "x.....x.", "x..x.x..", "x......."),
    forms=("AABA", "ABBAAB", "ABBAB"), bars_per_part=8,
)

performance = Performance(
    tempo=(72, 88), modes=("minor", "dorian", "mixolydian"),
    voices=("air.mood", "ambient_bass_2"),
    borrow_basses=("experimental_bass_2", "film_bass_1"),
    pad=Pad("../synthwave/afterglow.mood", level=.074, voicing="seventh", bars="xxxx.xx."),
    octave_lift=False, dynamics=Swell(12, 6, .7),
    effects=Effects(chorus=.72, echo=1, loop_seconds=(3.8, 6.4), feedback=(.68, .80),
                    echo_mix=.72, damping=.21, reverb=1, reverb_mix=.55),
)
