"""Jarre influence. A rotating figure under a resonant phaser sweep."""
from muse.song import Figures
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, prefer, resolve_to


def contour(bar, step, wave):
    return wave[(step + bar // 2) % 8] + (bar // 4) % 2


score = generator(
    name="Ion Tide",
    approach="arpeggio",
    lead="xxxxxxxx",
    bass="x...x.x.",
    chord_every=2,
    harmony=(prefer("descending fifths"),),
    melody=(at(4, resolve_to("third")), at(8, resolve_to("root"))),
    shape=0,
    bass_part="root",
    center=6,
)


def entries(bar):
    return "xxxxxx.." if bar % 4 == 3 else "xxxxxxxx"


# Pick a statement and a contrasting reply for the whole piece.
figures = Figures(
    lines=(
        (0, 2, 4, 7, 4, 2, 5, 3),
        (0, 4, 7, 9, 7, 5, 4, 2),
        (0, 7, 4, 2, 5, 7, 4, 2),
        (0, 5, 2, 7, 4, 9, 7, 4),
        (0, 4, 2, 5, 7, 6, 4, 2),
        (0, 5, 7, 2, 4, 2, 7, 4),
    ),
    keys=('A', 'C', 'D', 'E', 'G'),
    rhythms=(score.lead, 'xxxxxx.x', 'xxx.xxxx', 'x.xxx.xx'),
    bass=(score.bass, 'x..x..x.', 'x...x..x'),
    forms=('AABA', 'ABBA', 'AABAB'),
    bars_per_part=4,
)


performance = Performance(
    tempo=(96, 116),
    modes=('minor', 'dorian', 'major'),
    voices=('post_punk_lead_1', 'ambient_bass_2'),
    borrow_leads=('berlin_school_lead_2', 'synthwave_lead_0'),
    borrow_basses=('synthwave_bass_1', 'experimental_bass_2'),
    octave_lift=False,
    variation='gentle bar',
    effects=Effects(phaser=1, slow_sweep=True, echo=1, echo_mix=0.31, reverb=1),
)
