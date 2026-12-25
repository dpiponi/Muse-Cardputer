"""Dark sequence: a darkwave arrangement."""
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, resolve_to

score = generator(
    name="Dark sequence",
    approach="arpeggio",
    # Eight eighth-note steps, left to right: x = play, . = rest.
    lead="xxxxxxxx",
    bass="xx.xx.xx",
    chord_every=1,  # bars per chord
    melody=(
        at(8, resolve_to("root")),
    ),
    shape=2,        # motif offset or arpeggio pattern (0–3)
    bass_part="chord tones",
    center=8,       # position in the chosen scale
)


performance = Performance(
    tempo=(104, 126),
    modes=('minor', 'harmonic_minor', 'phrygian'),
    voices='darkwave',
    effects=Effects(phaser=0.8, tremolo=0.65, saturation=0.6),
)
