"""Caterina Barbieri influence. Remove voices from a repeating high-low figure."""
from muse.song import Figures
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, avoid, resolve_to


def entries(bar):
    return ("xxxxxxxx", "x.xx.xxx", "x..xx.x.", "x...x...")[min(bar, 15 - bar) // 2]


def contour(bar, step, figure):
    return figure[(step + 2 * (bar // 4)) % 8]


score = generator(
    name="Prism Ladder",
    approach="arpeggio",
    lead="xxxxxxxx",
    bass="x...x...",
    chord_every=2,
    harmony=(avoid("repeated chords"),),
    melody=(at(4, resolve_to("third")), at(8, resolve_to("root"))),
    shape=0,
    bass_part="root",
    center=5,
)


# Pick a statement and a contrasting reply for the whole piece.
figures = Figures(
    lines=(
        (0, 8, 2, 6, 4, 9, 2, 7),
        (0, 9, 2, 7, 4, 8, 1, 6),
        (1, 7, 3, 8, 5, 9, 2, 6),
        (2, 8, 4, 7, 0, 9, 3, 6),
        (2, 9, 4, 7, 1, 8, 3, 6),
        (0, 7, 1, 6, 2, 9, 4, 8),
    ),
    keys=('C', 'D', 'F', 'G', 'A'),
    rhythms=(score.lead, 'xxxxxx.x', 'xxx.xxxx'),
    bass=(score.bass, 'x..x....', 'x.....x.'),
    forms=('ABBA', 'AABBA', 'ABA'),
    bars_per_part=8,
)


performance = Performance(
    tempo=(80, 112),
    modes=('lydian', 'dorian', 'minor'),
    voices=('experimental_lead_1', 'experimental_bass_1'),
    borrow_leads=('berlin_school_lead_1', 'progressive_techno_lead_0'),
    borrow_basses=('experimental_bass_0', 'synthwave_bass_1'),
    variation='slow',
    effects=Effects(chorus=0.8, reverb=1, saturation=1),
)
