"""Vangelis influence. A sustained brass call and a broad descending response."""
from muse.song import Figures
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, prefer, resolve_to


def contour(bar, step, rise):
    return rise[bar % 8] + (0, 0, 0, 1, 3, 2, 1, 0)[step]


score = generator(
    name="Solar Crown",
    approach="melody",
    lead="x..xx.x.",
    bass="x.......",
    chord_every=2,
    harmony=(prefer("repeated chords"),),
    melody=(at(4, resolve_to("third")), at(8, resolve_to("root"))),
    shape=0,
    bass_part="root",
    center=7,
)


def entries(bar):
    return "xxxxxx.." if bar % 4 == 3 else "xxxxxxxx"


# Pick a statement and a contrasting reply for the whole piece.
figures = Figures(
    lines=(
        (0, 2, 4, 3, 6, 5, 2, 0),
        (0, 0, 2, 4, 5, 7, 4, 2),
        (4, 2, 0, 2, 3, 5, 4, 2),
        (0, 2, 5, 7, 4, 4, 2, 0),
        (0, 3, 5, 2, 4, 6, 3, 0),
        (0, 2, 4, 5, 4, 6, 7, 5),
    ),
    keys=('A', 'Bb', 'C', 'D', 'F', 'G'),
    rhythms=(score.lead, 'x...xx.x', 'x.x..xx.', 'x..x.x..'),
    bass=(score.bass, 'x...x...', 'x.....x.'),
    forms=('AABA', 'ABA', 'ABBA'),
    bars_per_part=8,
)


performance = Performance(
    tempo=(72, 90),
    modes=('minor', 'dorian', 'major'),
    voices=('synthwave_lead_0', 'film_bass_1'),
    borrow_leads=('film_lead_0', 'synthwave_lead_1'),
    borrow_basses=('film_bass_2', 'ambient_bass_2'),
    octave_lift=False,
    variation='gentle bar',
    hold='legato',
    effects=Effects(chorus=1, reverb=1, reverb_mix=0.53),
)
