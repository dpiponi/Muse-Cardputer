"""Sharp sequence: a post punk arrangement."""
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, resolve_to

score = generator(
    name="Sharp sequence",
    approach="arpeggio",
    # Eight eighth-note steps, left to right: x = play, . = rest.
    lead="xx.xx.xx",
    bass="xx.xx.xx",
    chord_every=1,  # bars per chord
    melody=(
        at(8, resolve_to("root")),
    ),
    shape=1,        # motif offset or arpeggio pattern (0–3)
    bass_part="driving",
    center=8,       # position in the chosen scale
)


performance = Performance(
    tempo=(118, 142),
    modes=('minor', 'dorian', 'phrygian'),
    voices='post_punk',
    effects=Effects(chorus=0.8, tremolo=0.65, tremolo_beats=1, saturation=0.6, bass_drive=True),
)
