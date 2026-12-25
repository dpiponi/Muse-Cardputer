"""Pipe and tabor hornpipe. Repeat the low strain, then answer it higher."""
from muse.song import Figures
from muse.performance import FramePattern, Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, chord, prefer, resolve_to


def contour(bar, step, low):
    # The high strain follows the low tune with a different interval at each step.
    high = tuple(a + b for a, b in zip(low, (4, 1, 3, 4, -1, 1, 1, 2)))
    strain = low if bar < 8 else high
    if bar % 4 == 3:
        return (3, 2, 1, -1, 0, 1, 0, 0)[step]
    return strain[step] + (0, 2, -1, 0)[bar % 4]


score = generator(
    name="Mill Green",
    approach="melody",
    lead="xxxxxxxx",
    bass="x.x.x.x.",
    chord_every=1,
    harmony=(
        prefer("descending fifths"),
        at(5, chord(0)),
    ),
    melody=(
        at(4, resolve_to("third")),
        at(8, resolve_to("root")),
    ),
    shape=0,
    bass_part="root",
    center=9,
)


def entries(bar):
    return "xxxxxx.." if bar % 4 == 3 else "xxxxxxxx"


# Pick a statement and a contrasting reply for the whole piece.
figures = Figures(
    lines=(
        (0, 1, 2, 0, 3, 2, 1, -1),
        (0, 2, 1, 2, 4, 3, 1, 0),
        (2, 1, 0, -1, 0, 2, 3, 1),
        (0, 2, 4, 3, 2, 1, 2, 0),
        (2, 3, 4, 2, 1, 0, -1, 0),
        (0, 1, 3, 2, 4, 2, 1, 0),
    ),
    keys=('D', 'G', 'A', 'C', 'F'),
    rhythms=(score.lead, 'xxx.xxxx', 'x.xxxxx.', 'xxxxx.xx'),
    bass=(score.bass, 'x...x.x.', 'x.x.x..x'),
    forms=('ABBA', 'AABA', 'ABA'),
    bars_per_part=4,
)


performance = Performance(
    tempo=(82, 106),
    modes=('dorian', 'mixolydian', 'major'),
    voices=('english_folk_lead_0', 'english_folk_bass_0'),
    borrow_leads=('english_folk_lead_1', 'english_folk_lead_2'),
    borrow_basses=('baroque_bass_1',),
    variation='step',
    drums=FramePattern(centre="x...x...", rim="..x...x.", lilt=1.25),
    effects=Effects(reverb=1),
)
