"""A slow reed air over a bowed open fifth. Leave room to breathe."""
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, chord, prefer, resolve_to


def contour(bar, step):
    arc = (0, 1, 3, 2, 4, 2, 1, -1)
    return arc[bar % 8] + (0, 0, 0, 1, 2, 2, 1, 0)[step]


score = generator(
    name="Chalk Down",
    approach="motif",
    lead="x..xx.x.",
    bass="x.......",
    chord_every=2,
    harmony=(
        prefer("repeated chords"),
        at(5, chord(0)),
    ),
    melody=(
        at(4, resolve_to("third")),
        at(8, resolve_to("root")),
    ),
    shape=0,
    bass_part="root",
    center=7,
)


def entries(bar):
    return "xxxxxx.." if bar % 4 == 3 else "xxxxxxxx"


performance = Performance(
    tempo=(82, 106),
    modes=('dorian', 'mixolydian', 'major'),
    voices=('english_folk_lead_1', 'english_folk_bass_1'),
    borrow_leads=('english_folk_lead_0', 'film_lead_1'),
    borrow_basses=('english_folk_bass_0', 'film_bass_1'),
    variation='step',
    hold='legato',
    effects=Effects(reverb=1),
)
