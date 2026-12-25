"""Cold War espionage. A struck-string signal keeps changing its last note."""
from muse.arrangement import generator
from muse.constraints import at, chord, resolve_to
from muse.performance import Effects, Performance
from muse.song import Figures

score = generator(
    name="Dead Letter", approach="arpeggio", center=7, shape=0,
    lead="x.xx..x.", bass="x...x..x", bass_part="chord tones",
    chord_every=1, harmony=(at(5, chord(4)), at(8, chord(3))),
    melody=(at(4, resolve_to("fifth")), at(8, resolve_to("root"))),
)


def contour(bar, step, signal):
    # State the signal, turn its ending down, then answer from higher up.
    if bar % 4 == 1:
        return signal[step] - (2 if step >= 4 else 0)
    if bar % 4 == 2:
        return signal[7 - step] + 3
    return signal[step]


def entries(bar):
    # Leave a whole bar to the low reed before the second statement.
    if bar % 16 == 6:
        return "........"
    if bar % 4 == 3:
        return "x...x..."
    if bar % 8 == 5:
        return "x......."
    return "xxxxxxxx"


figures = Figures(
    lines=(
        (0, 1, 0, -1, 0, 3, 2, 1),
        (2, 3, 2,  0, 1, 0, -1, 0),
        (0, 0, 4,  3, 1, 2, 1, 0),
        (4, 3, 1,  2, 0, -1, 0, 1),
        (0, 2, 1,  0, -2, -1, 0, 2),
        (2, 1, 0,  3, 4, 3, 2, 0),
    ),
    keys=("C", "D", "Eb", "F", "G", "A"),
    rhythms=(score.lead, "xx...x.x", "x..xx..x", "x.x..xx."),
    bass=(score.bass, "x..x..x.", "x.x..x.x", "x...x.x."),
    forms=("AABA", "ABBA", "ABAAB", "ABBABA"),
    bars_per_part=4,
)

performance = Performance(
    tempo=(72, 96), modes=("harmonic_minor", "phrygian", "minor"),
    voices=("cipher.mood", "low_reed.mood"), hold="pitch", octave_lift=False,
    # Keep the struck strings auto-balanced and let the reed carry the gaps.
    gains=(0, 0.14),
    effects=Effects(reverb=1, reverb_mix=.34, tremolo=.28, tremolo_beats=3),
)
