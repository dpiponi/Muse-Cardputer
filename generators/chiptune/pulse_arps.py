"""Pulse arps: a chiptune arrangement."""
from muse.performance import Performance
from muse.arrangement import Counterpoint, generator
from muse.constraints import at, resolve_to

score = generator(
    name="Pulse arps",
    approach="arpeggio",
    # Eight eighth-note steps, left to right: x = play, . = rest.
    lead="xxxxxxxx",
    bass="xxxxxxxx",
    chord_every=1,  # bars per chord
    melody=(
        at(8, resolve_to("root")),
    ),
    shape=2,        # motif offset or arpeggio pattern (0–3)
    bass_part="chord tones",
    center=10,       # position in the chosen scale
)


# Exchange short arcade runs and clipped offbeat replies.
counterpoint = Counterpoint(pairs=(
    ("xxxxxxxx", "x..x.x.x"),
    ("xx.xxxxx", "x.x.x..x"),
    ("xxxx.xxx", "x..xx..x"),
    ("xxx.xxxx", "x-.xx.x."),
))


performance = Performance(
    tempo=(138, 162),
    modes=('major', 'mixolydian', 'dorian'),
    voices='chiptune',
    borrow_leads=('experimental_lead_1',),
    borrow_basses=('post_punk_bass_2',),
)
