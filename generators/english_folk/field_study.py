"""A worn educational-film theme. The second pass loses pieces of the tune."""
from muse.performance import FramePattern, Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, chord, avoid, resolve_to


def contour(bar, step):
    figure = (0, 0, 4, 2, 0, -1, 0, 1)
    return figure[step] + (0, 2, -2, 1)[bar // 4]


score = generator(
    name="Field Study",
    approach="motif",
    lead="x.xx.x.x",
    bass="x..x..x.",
    chord_every=2,
    harmony=(
        avoid("repeated chords"),
        at(5, chord(0)),
    ),
    melody=(
        at(4, resolve_to("third")),
        at(8, resolve_to("root")),
    ),
    shape=0,
    bass_part="chord tones",
    center=8,
)


def entries(bar):
    if bar >= 8:
        return "x..x...x" if bar % 2 else "x.x..x.."
    return "xxxxxx.." if bar % 4 == 3 else "xxxxxxxx"


performance = Performance(
    tempo=(82, 106),
    modes=('dorian', 'mixolydian', 'major'),
    voices=('english_folk_lead_2', 'english_folk_bass_2'),
    borrow_leads=('film_lead_1', 'experimental_lead_2'),
    borrow_basses=('ambient_bass_2', 'english_folk_bass_1'),
    variation='step',
    drums=FramePattern(centre="x..x....", rim="....x..." "....x..x"),
    effects=Effects(reverb=1),
)
