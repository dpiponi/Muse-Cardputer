"""Early Three 6 Mafia influence. Detuned funeral bells and triplet hat fills."""
from muse.song import Figures
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, prefer, resolve_to


def contour(bar, step, toll):
    return toll[step] - (2 if bar % 4 == 3 else 0)


score = generator(
    name="Cellar Tape",
    approach="motif",
    lead="x..x.x..",
    bass="x..x..x.",
    chord_every=2,
    harmony=(prefer("repeated chords"),),
    melody=(at(4, resolve_to("third")), at(8, resolve_to("root"))),
    shape=0,
    bass_part="root",
    center=7,
)


def entries(bar):
    return "x..xxx.." if bar % 4 == 3 else "xxxxxxxx"


# Pick a statement and a contrasting reply for the whole piece.
figures = Figures(
    lines=(
        (4, 4, 3, 1, 0, 0, 1, 0),
        (7, 4, 4, 3, 1, 0, -1, 0),
        (0, 1, 4, 3, 4, 1, 0, -1),
        (5, 5, 4, 2, 1, 1, 0, 0),
        (4, 3, 0, -1, 0, 3, 1, 0),
        (2, 1, 0, 4, 1, 0, -1, -2),
    ),
    keys=('A', 'C', 'D', 'E', 'F#'),
    rhythms=(score.lead, 'x...x..x', 'x.x..x..', '.x.x..x.'),
    bass=(score.bass, 'x...x.x.', 'x.x...x.'),
    forms=('AAAB', 'AABA', 'ABBABA'),
    bars_per_part=2,
)


performance = Performance(
    tempo=(72, 84),
    modes=('phrygian', 'harmonic_minor', 'minor'),
    voices=('hip_hop_lead_0', 'hip_hop_bass_0'),
    borrow_leads=('ambient_lead_1', '../film/cipher.mood'),
    borrow_basses=('darkwave_bass_1', 'synthwave_bass_1'),
    octave_lift=False,
    variation='two bars',
    drums='pattern',
    kick='x.....x....x....',
    snare='....x.......x...',
    hats='x.x.xxx.x.x.x.x.',
    kick_fill='.............x..',
    hat_levels=(0.055, 0.08),
    roll=True,
    effects=Effects(reverb=1),
)
