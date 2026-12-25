"""Shadow Melody. A clipped pickup, a vaulted cry, then a descending answer."""
from muse.arrangement import generator
from muse.constraints import at, require, resolve_to
from generators import rhythms
from muse.performance import Effects, Performance
from muse.song import Figures

score = generator(
    name="Shadow melody",
    approach="melody",
    lead="xxxxxxxx",
    bass="x.x.x.x.",
    chord_every=1,
    harmony=(require("no repeated chords"),),
    melody=(at(8, resolve_to("root")),),
    shape=0,
    bass_part="driving",
    center=9,
)

# Each line gives the pickup, peak, fall and the ending of the reply.
# The first and third bars repeat the call against different chords.
figures = Figures(
    lines=(
        (0, 5, 4, 3, 1, 2, 1, 0),
        (1, 6, 5, 4, 2, 3, 0, -1),
        (2, 7, 6, 4, 5, 2, 1, 0),
        (-1, 4, 3, 2, 0, 1, -1, -2),
        (0, 6, 4, 5, 2, 1, 3, 2),
        (2, -2, -1, 1, 4, 3, 2, 0),
        (1, 5, 3, 2, 4, 1, 0, -2),
        (3, -1, 0, 2, 5, 4, 1, 0),
    ),
    keys=("A", "B", "C", "D", "E", "G"),
    rhythms=(score.lead, ".xxxxxxx", "xxxx.xxx", ".xx.xxxx"),
    bass=(score.bass, "x..xx..x", "x.x..x.x"),
    forms=("AABA", "ABBA", "AABABA"),
    bars_per_part=4,
)


def entries(bar):
    # Leave air before the pickup and sustain the peak across three eighths.
    return ("xxx..x--", ".x-xx.xx", ".xx..x--", "xx.xxx-.")[bar % 4]


def contour(bar, step, line):
    pickup, peak, fall, turn, dip, rise, tail, end = line
    if bar % 4 in (0, 2):
        return (pickup, pickup, pickup, pickup, peak, peak, peak, peak)[step]
    if bar % 4 == 1:
        return (peak, fall, fall, turn, dip, dip, rise, tail)[step]
    return (turn, dip, dip, rise, tail, end, end, end)[step]


performance = Performance(
    tempo=(100, 124),
    modes=("harmonic_minor", "minor", "phrygian"),
    voices=("goth_lead_3", "goth_bass_0"),
    borrow_basses=('post_punk_bass_1', 'goth_bass_1'),
    drums=rhythms.goth,
    effects=Effects(chorus=0.5, echo=0.35, echo_mix=0.19, reverb=1),
)
