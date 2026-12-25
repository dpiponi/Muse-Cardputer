"""Triad Weave. Each held reed note completes a pair of harpsichord notes."""
from muse.performance import Performance
from muse.arrangement import BassCosts, generator
from muse.constraints import at, chord, prefer, resolve_to

score = generator(
    name="Triad Weave",
    approach="arpeggio",
    # Eight eighth-note steps, left to right: x = play, . = rest.
    lead="xxxxxxxx",
    bass="x.x.x.x.",
    chord_every=1,  # bars per chord
    harmony=(
        prefer("descending fifths"),
        at(4, chord(3)),
        at(5, chord(0)),
        at(8, chord(3)),
    ),
    melody=(
        at(4, resolve_to("fifth")),
        at(8, resolve_to("root")),
    ),
    shape=1,        # motif offset or arpeggio pattern (0–3)
    bass_part="complete triads",
    center=8,       # position in the chosen scale
)


# Each semitone of bass travel costs one point. These penalties add to it.
voice_leading = BassCosts(
    centre=49, separation=3, variation=8,
    leap_after=7, leap=9, repeat=3,
    similar=3, parallel_perfect=35, perfect=0, dissonance=0,
)

performance = Performance(
    tempo=(98, 122),
    modes=('harmonic_minor', 'major', 'minor'),
    voices=("baroque_lead_1", "baroque_bass_3"),
    gains=(0.68, 0.21),
)
