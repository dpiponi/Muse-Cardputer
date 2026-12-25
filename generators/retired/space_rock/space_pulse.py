"""Space pulse: a space rock arrangement."""
from muse.performance import Effects, Performance
from muse.arrangement import euclidean, generator
from muse.constraints import at, resolve_to

score = generator(
    name="Space pulse",
    approach="arpeggio",
    # Eight eighth-note steps, left to right: x = play, . = rest.
    lead="x.x.x.xx",
    bass="x.x.x.x.",
    lead_variation=euclidean(3),  # sometimes use an evenly spaced rhythm
    chord_every=2,  # bars per chord
    melody=(
        at(8, resolve_to("root")),
    ),
    shape=3,        # motif offset or arpeggio pattern (0–3)
    bass_part="chord tones",
    center=8,       # position in the chosen scale
)


performance = Performance(
    tempo=(84, 108),
    modes=('dorian', 'mixolydian', 'lydian'),
    voices='space_rock',
    effects=Effects(phaser=0.8, echo=0.65, reverb=0.7, tremolo=0.65, saturation=0.6),
)
