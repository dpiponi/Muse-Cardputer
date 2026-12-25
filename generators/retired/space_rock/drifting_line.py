"""Drifting line: a space rock arrangement."""
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, resolve_to

score = generator(
    name="Drifting line",
    approach="melody",
    # Eight eighth-note steps, left to right: x = play, . = rest.
    lead="xxx.xxx.",
    bass="x...x...",
    chord_every=2,  # bars per chord
    melody=(
        at(8, resolve_to("root")),
    ),
    shape=0,        # motif offset or arpeggio pattern (0–3)
    bass_part="root",
    center=9,       # position in the chosen scale
)


performance = Performance(
    tempo=(84, 108),
    modes=('dorian', 'mixolydian', 'lydian'),
    voices='space_rock',
    effects=Effects(phaser=0.8, echo=0.65, reverb=0.7, tremolo=0.65, saturation=0.6),
)
