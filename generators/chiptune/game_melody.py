"""Game melody: a chiptune arrangement."""
from muse.performance import Performance
from muse.arrangement import generator
from muse.constraints import at, resolve_to

score = generator(
    name="Game melody",
    approach="melody",
    # Eight eighth-note steps, left to right: x = play, . = rest.
    lead="xxxxxxxx",
    bass="x.x.x.x.",
    chord_every=1,  # bars per chord
    melody=(
        at(8, resolve_to("root")),
    ),
    shape=0,        # motif offset or arpeggio pattern (0–3)
    bass_part="driving",
    center=10,       # position in the chosen scale
)


performance = Performance(
    tempo=(138, 162),
    modes=('major', 'mixolydian', 'dorian'),
    voices='chiptune',
    borrow_leads=('post_punk_lead_2',),
    borrow_basses=('hip_hop_bass_1',),
)
