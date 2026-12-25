"""Fatboy Slim influence. Chop a homegrown organ stab against a swung backbeat."""
from muse.arrangement import generator
from muse.constraints import at, prefer, resolve_to
from muse.performance import Effects, Kit, Performance
from muse.song import Figures

score = generator(
    name="Crate Digger", approach="melody", center=7, shape=0,
    lead="x..xx..x", bass="x.xx..x.", bass_part="chord tones", chord_every=2,
    harmony=(prefer("descending fifths"),), melody=(at(8, resolve_to("root")),),
)

def contour(bar, step, line):
    # Answer the first two bars with the same lick starting a beat later in the line.
    return line[(step + (2 if bar % 4 >= 2 else 0)) % 8] + (0, 2, -2, 0)[bar // 4]


def entries(bar):
    return "x...x..." if bar % 4 == 3 else "xxxxxxxx"


figures = Figures(
    lines=((0, 2, 3, 4, 0, -1, 0, 2), (4, 4, 2, 0, 1, 0, -2, 0),
           (2, 0, 4, 2, 3, 1, 0, -1), (0, -2, 0, 3, 5, 4, 2, 0),
           (3, 2, 0, -1, 0, 4, 3, 2), (1, 2, 4, 0, 2, 3, 0, 4)),
    keys=("C", "D", "E", "G", "Bb"),
    rhythms=(score.lead, "xx..x.x.", "x.x..xxx", "x..x.xx."),
    bass=(score.bass, "x..x.x.x", "x.x..xx.", "xx..x..x"),
    forms=("AABA", "ABBAAB", "AAABAB"), bars_per_part=2,
)

performance = Performance(
    tempo=(112, 123), modes=("mixolydian", "dorian", "minor"),
    voices=("../ambient/harbour_organ.mood", "post_punk_bass_1"),
    borrow_leads=("hip_hop_lead_1", "progressive_techno_lead_2"),
    borrow_basses=("hip_hop_bass_2", "../ambient/deep_water.mood"),
    octave_lift=False,
    drums="pattern", swing=57, roll=True,
    kick="x..x..x.x..x....", snare="....x.......x...",
    kick_fill="..............x.", snare_fill="..........x....x",
    hats="x.x.xxx.x.x.x.xx", hat_levels=(.12, .062),
    kit=Kit(snare="crack.mood"),
    chops="...f..r....t..rf",
    effects=Effects(route="drums", patch="bus.mood", mix=.6),
)
