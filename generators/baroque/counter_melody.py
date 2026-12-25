"""A harpsichord leads. A reed follows one bar later, an octave below."""
from muse.performance import Performance
from muse.arrangement import Counterpoint, VoiceWeights, generator
from muse.constraints import at, avoid, maximum_leap, prefer, resolve_to

score = generator(
    name="Octave Canon",
    approach="melody",
    # Eight eighth-note steps, left to right: x = play, . = rest.
    lead="xxxxxxxx",
    bass="........",  # The follower takes its rhythm from the leader.
    chord_every=1,  # bars per chord
    harmony=(
        prefer("descending fifths"),
    ),
    melody=(
        maximum_leap(5),
        prefer("stepwise motion"),
        avoid("repeated notes"),
        at(8, resolve_to("root")),
    ),
    shape=0,        # motif offset or arpeggio pattern (0–3)
    bass_part="octave canon",
    center=8,       # position in the chosen scale
)


# Relative to a stationary voice (1), favour contrary motion.
voice_leading = VoiceWeights(
    contrary=2.4, similar=.72, parallel_perfect=.035,
    perfect=.55, passing=.15, accented_dissonance=.008,
    separation=3, too_close=.002,
)

# Let the answering reed run while the harpsichord holds longer notes.
counterpoint = Counterpoint(pairs=(
    ("xxxxxxxx", "x---x-x."),
    ("xxx.xxxx", "x-x-x---"),
    ("xxxxxx.x", "x--.x-xx"),
    ("xx.xxxxx", "x--xx-.."),
    ("xxxx.xxx", "x-x.x--."),
    ("xxxxxxx.", "x---x--x"),
))


performance = Performance(
    tempo=(98, 122),
    modes=('harmonic_minor', 'major', 'minor'),
    voices=("baroque_lead_1", "baroque_bass_3"),
    gains=(0.68, 0.21),  # Keep the lower answer audible under the plucked attack.
)
