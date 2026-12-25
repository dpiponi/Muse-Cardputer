"""Abstract instrumental hip-hop. Chopped keys and a late backbeat."""
from muse.song import Figures
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, prefer, resolve_to


def contour(bar, step, line):
    return line[step] + (0, 1, 3, -2)[bar // 4]


score = generator(
    name="Cuttings",
    approach="melody",
    lead="xx..x.xx",
    bass="x..xx..x",
    chord_every=2,
    harmony=(prefer("descending fifths"),),
    melody=(at(4, resolve_to("third")), at(8, resolve_to("root"))),
    shape=0,
    bass_part="root",
    center=8,
)


def entries(bar):
    return "x..xxx.." if bar % 4 == 3 else "xxxxxxxx"


# Pick a statement and a contrasting reply for the whole piece.
figures = Figures(
    lines=(
        (2, 4, 3, 2, 0, 1, -1, 0),
        (0, 4, 2, 3, 5, 2, 1, -1),
        (5, 3, 2, 0, 1, 4, 3, 2),
        (0, 2, 5, 3, 2, 1, 0, -2),
        (4, 2, 1, 0, -2, 0, 3, 1),
        (2, 0, -1, 0, 2, 4, 1, 0),
    ),
    keys=('A', 'B', 'C', 'D', 'E', 'G'),
    rhythms=(score.lead, 'x..xxx.x', 'x.xx..x.', 'x.x..xx.'),
    bass=(score.bass, 'x..x.xx.', 'x.x...xx'),
    forms=('AABB', 'ABABA', 'AAABAB'),
    bars_per_part=2,
)


performance = Performance(
    tempo=(82, 96),
    modes=('phrygian', 'harmonic_minor', 'minor'),
    voices=('hip_hop_lead_2', 'hip_hop_bass_2'),
    borrow_leads=('experimental_lead_2', 'ambient_lead_1'),
    borrow_basses=('../ambient/deep_water.mood', 'ambient_bass_2'),
    octave_lift=False,
    variation='two bars',
    drums='pattern',
    kick='x....x....x.....',
    snare='....x.......x...',
    hats='x.x.x.xxx.x.x.xx',
    kick_fill='..............x.',
    hat_levels=(0.069, 0.037),
    swing=60,
    chops='...r...f..r....t',
    effects=Effects(reverb=1),
)
