"""Michael Nyman influence. A 3+3+2 reed riff against a driving plucked bass."""
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, resolve_to, avoid


def contour(bar, step):
    """Scale steps above the centre. Both counters start at zero."""
    riff = (3, 0, 0, 3, -1, 0, 2, 0)
    answer = (4, 2, 0, 1, -2, 0, 0, -2)
    return (answer if bar % 4 == 3 else riff)[step] + (bar // 4) % 2


score = generator(
    name="Iron Dance",
    approach="motif",
    lead="xx.xx.xx",
    bass="xxxxxxxx",
    chord_every=1,
    harmony=(avoid("repeated chords"),),
    melody=(at(4, resolve_to("third")), at(8, resolve_to("root"))),
    shape=0,
    bass_part="chord tones",
    center=8,
)


def entries(bar):
    return "xxxxxxxx"


performance = Performance(
    tempo=(92, 124),
    modes=('minor', 'major', 'dorian'),
    voices=('baroque_lead_2', 'baroque_bass_1'),
    borrow_leads=('baroque_lead_1', 'film_lead_2'),
    borrow_basses=('english_folk_bass_0', 'film_bass_0'),
    variation='slow',
    effects=Effects(chorus=0.8, reverb=1),
)
