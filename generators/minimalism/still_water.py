"""Max Richter influence. A sparse bell phrase unfolds over sustained strings."""
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, chord, resolve_to


def contour(bar, step):
    """Scale steps above the centre. Both counters start at zero."""
    line = (0, 0, 0, 2, 1, 1, -1, -1)
    rise = (0, 1, 2, 4, 5, 3, 2, 0)[bar // 2]
    return line[step] + rise


score = generator(
    name="Still Water",
    approach="melody",
    lead="x..xx.x.",
    bass="x.......",
    chord_every=2,
    harmony=(at(5, chord(2)),),
    melody=(at(4, resolve_to("third")), at(8, resolve_to("root"))),
    shape=0,
    bass_part="root",
    center=9,
)


def entries(bar):
    return "x...x..." if bar < 4 or bar >= 14 else "xxxxxxxx"


performance = Performance(
    tempo=(92, 124),
    modes=('minor', 'major', 'dorian'),
    voices=('ambient_lead_1', 'film_bass_1'),
    borrow_leads=('hip_hop_lead_2', '../film/cipher.mood', "../../examples/starter/fm_bell.mood"),
    borrow_basses=('ambient_bass_2', 'hip_hop_bass_2'),
    variation='slow',
    hold='pedal',
    effects=Effects(chorus=0.8, reverb=1),
)
