"""Star Wars influence. Rising brass calls and short low string answers."""
from muse.song import Figures
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, chord, resolve_to

score = generator(
    name="Dawn patrol",
    approach="arpeggio",
    lead="x..xxx.x",
    bass="x.xx.xx.",
    chord_every=1,
    harmony=(
        at(5, chord(4)),
        at(8, chord(3)),
    ),
    melody=(
        at(4, resolve_to("fifth")),
        at(8, resolve_to("root")),
    ),
    shape=0,
    bass_part="chord tones",
    center=8,
)


def contour(bar, step, call):
    answer = (7, 7, 7, call[4], call[3], 2, 2, 0)
    return (answer if bar % 2 else call)[step] - 2 + (2 if bar % 8 >= 4 else 0)


def entries(bar):
    return "x..xx..." if bar % 4 == 3 else "xxxxxxxx"


# Pick a statement and a contrasting reply for the whole piece.
figures = Figures(
    lines=(
        (0, 0, 0, 3, 5, 7, 7, 5),
        (0, 2, 0, 2, 4, 7, 5, 4),
        (0, 4, 0, 4, 5, 7, 9, 7),
        (0, 0, 0, 2, 5, 7, 4, 2),
        (0, 2, 0, 5, 4, 7, 7, 5),
        (0, 4, 0, 2, 7, 5, 4, 2),
    ),
    keys=('C', 'D', 'Eb', 'F', 'G', 'Bb'),
    rhythms=(score.lead, 'x.xx.x.x', 'x...xxxx', 'x.x.x.xx'),
    bass=(score.bass, 'x.x.x.x.', 'x..xx.xx'),
    forms=('AABA', 'ABBA', 'ABAAB'),
    bars_per_part=4,
)


performance = Performance(
    tempo=(72, 96),
    modes=('major', 'lydian', 'minor'),
    voices=('film_lead_0', 'film_bass_0'),
    dynamics=1,
    variation='none',
    hold='pitch',
    effects=Effects(chorus=0.8, echo=0.65, reverb=1),
)
