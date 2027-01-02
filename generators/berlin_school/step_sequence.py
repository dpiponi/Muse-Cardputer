"""Two sequencers swap the fast and slow lines every bar."""
from muse.performance import EchoBend, Effects, Performance, Swell
from muse.arrangement import Counterpoint, generator
from muse.constraints import at, prefer, resolve_to

score = generator(
    name="Step sequence",
    approach="arpeggio",
    # Eight eighth-note steps, left to right: x = play, . = rest.
    lead="xxxxxxxx",
    bass="xxxxxxxx",
    chord_every=1,  # bars per chord
    harmony=(prefer("descending fifths"),),
    melody=(
        at(8, resolve_to("root")),
    ),
    shape=0,        # motif offset or arpeggio pattern (0–3)
    bass_part="chord tones",
    center=8,       # position in the chosen scale
)


# Leave space for the echoes, then pass the moving pulse to the bass.
counterpoint = Counterpoint(pairs=(
    ("xxxxxxxx", "x..x..x."),
    ("xxx.xxx.", "x-x.x-.."),
    ("xx.xxxxx", "x..xx..x"),
    ("xxxx.xxx", "x--.x.x."),
    ("xx.x-xxx", "x...x--."),
    ("x.xxxx.x", "x-.x..x."),
    ("xxx.x-xx", "x..x-.x."),
))


performance = Performance(
    tempo=(112, 126),
    modes=('minor', 'dorian', 'mixolydian'),
    voices=("rotor.mood", "berlin_school_bass_2"),
    borrow_leads=("berlin_school_lead_1",), borrow_basses=("synthwave_bass_2",),
    dynamics=Swell(10, 5, .74), octave_lift=False,
    effects=Effects(echo=.94, dotted=.62, echo_mix=.46, feedback=(.39, .63),
                    phaser=.61, reverb=.5, damping=.42,
                    bend=EchoBend(amount=.20, every=12)),
)
