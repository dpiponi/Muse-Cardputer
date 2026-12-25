"""Kaitlyn Aurelia Smith influence. Interlocking five- and seven-step gestures."""
from muse.performance import Effects, Performance
from muse.arrangement import euclidean, generator
from muse.constraints import at, prefer, resolve_to


def entries(bar):
    return euclidean(5, rotate=bar // 2)


def contour(bar, step):
    tick = bar * 8 + step
    curl = (0, 2, -1, 4, 1)
    drift = (0, 1, 2, 3, 2, 1, -1)
    return curl[tick % 5] + drift[tick % 7]


score = generator(
    name="Leaf Circuit",
    approach="melody",
    lead="xxxxxxxx",
    bass="x..x..x.",
    chord_every=1,
    harmony=(prefer("descending fifths"),),
    melody=(at(4, resolve_to("third")), at(8, resolve_to("root"))),
    shape=0,
    bass_part="chord tones",
    center=8,
)


performance = Performance(
    tempo=(80, 112),
    modes=('lydian', 'dorian', 'minor'),
    voices=('experimental_lead_0', 'experimental_bass_0'),
    borrow_leads=('experimental_lead_1', 'ambient_lead_1'),
    borrow_basses=('experimental_bass_1', 'berlin_school_bass_1'),
    variation='slow',
    effects=Effects(chorus=0.8, reverb=1, saturation=1),
)
