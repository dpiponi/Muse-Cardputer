"""Trance arp: a trance arrangement."""
from generators import rhythms
from muse.performance import Effects, Performance
from muse.arrangement import euclidean, generator
from muse.constraints import at, resolve_to

score = generator(
    name="Trance arp",
    approach="arpeggio",
    # Eight eighth-note steps, left to right: x = play, . = rest.
    lead="xxxxxxxx",
    bass=".x.x.x.x",
    lead_variation=euclidean(5, rotate=1),  # sometimes use an evenly spaced rhythm
    chord_every=1,  # bars per chord
    melody=(
        at(8, resolve_to("root")),
    ),
    shape=2,        # motif offset or arpeggio pattern (0–3)
    bass_part="root",
    center=9,       # position in the chosen scale
)


performance = Performance(
    tempo=(128, 144),
    modes=('minor', 'dorian', 'major'),
    voices='trance',
    borrow_leads=('berlin_school_lead_1', 'experimental_lead_1'),
    borrow_basses=('berlin_school_bass_1',),
    octave_lift=False,
    drums=rhythms.trance,
    effects=Effects(chorus=0.8, echo=0.65, reverb=0.7, saturation=0.6, bass_drive=True),
)
