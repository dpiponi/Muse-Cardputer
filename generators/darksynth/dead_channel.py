"""Perturbator influence. Long, uneasy lines over a half-time backbeat."""
from muse.arrangement import generator
from muse.constraints import at, prefer, resolve_to
from muse.performance import Effects, Performance
from muse.song import Figures

score = generator(
    name="Dead Channel", approach="melody",
    lead="xxxxxxxx", bass="x..x.xx.", chord_every=2,
    harmony=(prefer("descending fifths"),),
    melody=(at(4, resolve_to("third")), at(8, resolve_to("root"))),
    shape=0, bass_part="driving", center=7,
)

# Hold the first cry across the beat, then leave the bass alone.
def entries(bar):
    return (
        "x---..x.", "x--..x..", "........", "x..x..xx",
        "x----...", "..xx..x.", "x--..x..", "...x..x.",
    )[bar]


def contour(bar, step, line):
    return line[(step + bar // 2) % 8] + (0, -2, 3, -1)[bar // 2]


figures = Figures(
    lines=(
        (7, 6, 4, 3, 4, 2, 1, 0),
        (0, 1, 4, 5, 4, 1, 0, -1),
        (4, 2, 3, 1, 0, -2, 1, 2),
        (2, 5, 3, 4, 6, 4, 3, 1),
        (1, 0, -2, 4, 3, 5, 4, 2),
        (5, 4, 0, 1, 4, 3, 1, 0),
    ),
    keys=("A", "B", "C", "D", "F#"),
    rhythms=(score.lead, "xxxxxx.x", "xxx.xxxx", "xxxxx.xx"),
    bass=(score.bass, "xx..x..x", "x.x..xx.", "x..xx.x."),
    forms=("ABBA", "AABAB", "ABAAB"), bars_per_part=4,
)

performance = Performance(
    tempo=(102, 119), modes=("harmonic_minor", "minor", "phrygian"),
    voices=("darksynth_lead_1", "darksynth_bass_1"),
    borrow_leads=('darkwave_lead_2', 'goth_lead_2'),
    borrow_basses=('darksynth_bass_0', 'berlin_school_bass_2'),
    bars=8, variation="slow", octave_lift=False,
    drums="pattern", kick="x.....x...x....x", snare="........x.......",
    hats="x.x.x..xx.x.x...", kick_fill=".............x..", sweep=88,
    effects=Effects(phaser=.55, slow_sweep=True, echo=.85, dotted=.65,
                    echo_mix=.30, reverb=1, reverb_mix=.28),
)
