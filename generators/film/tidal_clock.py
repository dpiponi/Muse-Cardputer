"""Interstellar influence. A growing organ ostinato over long pedal notes."""
from muse.performance import Swell, Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, chord, resolve_to

score = generator(
    name="Tidal clock",
    approach="motif",
    lead="xxxxxxxx",
    bass="x.......",
    chord_every=2,
    harmony=(
        at(5, chord(1)),
    ),
    melody=(
        at(4, resolve_to("fifth")),
        at(8, resolve_to("root")),
    ),
    shape=0,
    bass_part="root",
    center=8,
)


def contour(bar, step):
    return (3 if step % 2 else 0) + (2 if bar % 16 >= 8 else 0)


def entries(bar):
    return ("x...x...", "x.x.x.x.", "x.xxx.xx", "xxxxxxxx")[bar // 4]


performance = Performance(
    tempo=(72, 96),
    modes=('major', 'lydian', 'minor'),
    voices=('film_lead_2', 'film_bass_2'),
    borrow_leads=('baroque_lead_2',),
    borrow_basses=('film_bass_1', 'ambient_bass_1'),
    dynamics=Swell(rise=14, fall=2, floor=.48),
    variation='four steps',
    hold='pedal',
    effects=Effects(chorus=0.8, echo=0.65, reverb=1),
)
