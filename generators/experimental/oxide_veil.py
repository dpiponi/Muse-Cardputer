"""Alessandro Cortini influence. Slowly beating oscillators over a held pedal."""
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, prefer, resolve_to


def entries(bar):
    return "x...x..." if bar in (6, 7, 9, 10) else "x......."


def contour(bar, step):
    arch = (0, 0, 1, 2, 4, 3, 1, 0)
    return arch[bar // 2] + (2 if step == 4 else 0)


score = generator(
    name="Oxide Veil",
    approach="motif",
    lead="xxxxxxxx",
    bass="x.......",
    chord_every=2,
    harmony=(prefer("repeated chords"),),
    melody=(at(4, resolve_to("third")), at(8, resolve_to("root"))),
    shape=0,
    bass_part="root",
    center=6,
)


performance = Performance(
    tempo=(80, 112),
    modes=('lydian', 'dorian', 'minor'),
    voices=('experimental_lead_2', 'experimental_bass_2'),
    borrow_leads=('synthwave_lead_1', 'goth_lead_1'),
    borrow_basses=('space_rock_bass_1', 'film_bass_1'),
    variation='slow',
    hold='legato',
    effects=Effects(chorus=0.8, reverb=1, saturation=1),
)
