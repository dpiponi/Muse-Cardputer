"""Sparse ripples: a ambient arrangement."""
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, resolve_to

score = generator(
    name="Sparse ripples",
    approach="arpeggio",
    # Eight eighth-note steps, left to right: x = play, . = rest.
    lead="x.x.x..x",
    bass="x.......",
    chord_every=2,  # bars per chord
    melody=(
        at(8, resolve_to("root")),
    ),
    shape=3,        # motif offset or arpeggio pattern (0–3)
    bass_part="root",
    center=9,       # position in the chosen scale
)


performance = Performance(
    tempo=(60, 72),
    modes=('lydian', 'dorian', 'minor'),
    voices='ambient',
    borrow_leads=('experimental_lead_1', 'progressive_techno_lead_0'),
    borrow_basses=('film_bass_1',),
    effects=Effects(chorus=0.8, echo=0.65, reverb=0.7),
)
