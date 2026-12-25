"""Philip Glass influence. Add notes to a rolling cell, then peel them away."""
from muse.song import Figures
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, resolve_to, prefer


def contour(bar, step, cell):
    """Scale steps above the centre. Both counters start at zero."""
    length = (3, 4, 5, 6, 7, 8, 6, 4)[bar // 2]
    return cell[((bar % 2) * 8 + step) % length]


score = generator(
    name="Folding Light",
    approach="arpeggio",
    lead="xxxxxxxx",
    bass="x...x...",
    chord_every=2,
    harmony=(prefer("descending fifths"),),
    melody=(at(4, resolve_to("third")), at(8, resolve_to("root"))),
    shape=0,
    bass_part="root",
    center=6,
)


def entries(bar):
    return "xxxxxxxx"


# Pick a statement and a contrasting reply for the whole piece.
figures = Figures(
    lines=(
        (0, 2, 4, 2, 5, 7, 4, 2),
        (0, 4, 2, 4, 7, 5, 2, 4),
        (0, 2, 5, 2, 7, 2, 5, 4),
        (0, 7, 4, 2, 5, 7, 4, 2),
        (0, 5, 2, 4, 2, 5, 7, 4),
        (4, 2, 0, 2, 4, 7, 5, 2),
    ),
    keys=('C', 'D', 'E', 'F', 'G', 'A'),
    rhythms=(score.lead, 'xxxxxxx.', 'xxxx.xxx'),
    bass=(score.bass, 'x..x..x.', 'x.....x.'),
    forms=('ABA', 'AABBA', 'ABBA'),
    bars_per_part=16,
)


performance = Performance(
    tempo=(92, 124),
    modes=('minor', 'major', 'dorian'),
    voices=('film_lead_2', 'ambient_bass_2'),
    borrow_leads=('baroque_lead_2', 'ambient_lead_1', "../../examples/starter/fm_marimba.mood"),
    borrow_basses=('baroque_bass_1', 'film_bass_1'),
    variation='slow',
    effects=Effects(chorus=0.8, reverb=1),
)
