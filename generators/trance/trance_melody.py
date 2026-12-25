"""Trance melody: a trance arrangement."""
from generators import rhythms
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, resolve_to

score = generator(
    name="Trance melody",
    approach="melody",
    # Eight eighth-note steps, left to right: x = play, . = rest.
    lead="xx.xx.xx",
    bass=".x.x.x.x",
    chord_every=1,  # bars per chord
    melody=(
        at(8, resolve_to("root")),
    ),
    shape=0,        # motif offset or arpeggio pattern (0–3)
    bass_part="root",
    center=9,       # position in the chosen scale
)


performance = Performance(
    tempo=(128, 144),
    modes=('minor', 'dorian', 'major'),
    voices='trance',
    borrow_leads=('synthwave_lead_0', 'synthwave_lead_2'),
    borrow_basses=('berlin_school_bass_2',),
    octave_lift=False,
    drums=rhythms.trance,
    effects=Effects(chorus=0.8, echo=0.65, reverb=0.7, saturation=0.6, bass_drive=True),
)
