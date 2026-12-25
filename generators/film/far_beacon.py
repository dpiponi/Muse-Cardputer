"""Star Trek influence. Long flute phrases above a slowly moving string bed."""
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, avoid, chord, maximum_leap, prefer, resolve_to

score = generator(
    name="Far beacon",
    approach="melody",
    lead="x..xx.x.",
    bass="x.......",
    chord_every=2,
    harmony=(
        at(5, chord(2)),
    ),
    melody=(
        maximum_leap(5),
        prefer("stepwise motion"),
        avoid("repeated notes"),
        at(4, resolve_to("third")),
        at(8, resolve_to("root")),
    ),
    shape=0,
    bass_part="root",
    center=10,
)


def contour(bar, step):
    return (4 if bar % 4 == 2 else 0) if step == 0 else None


def entries(bar):
    return "x..xx..." if bar % 4 == 3 else "xxxxxxxx"


performance = Performance(
    tempo=(72, 96),
    modes=('major', 'lydian', 'minor'),
    voices=('film_lead_1', 'film_bass_1'),
    borrow_leads=('english_folk_lead_2', 'space_rock_lead_1'),
    borrow_basses=('ambient_bass_2',),
    dynamics=1.9,
    variation='bar',
    hold='legato',
    effects=Effects(chorus=0.8, echo=0.65, reverb=1),
)
