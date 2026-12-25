"""Goth sequence: a goth arrangement."""
from generators import rhythms
from muse.performance import Effects, Performance
from muse.arrangement import euclidean, generator
from muse.constraints import at, resolve_to

score = generator(
    name="Goth sequence",
    approach="arpeggio",
    # Eight eighth-note steps, left to right: x = play, . = rest.
    lead="xxxxxxxx",
    bass="xx.xx.xx",
    bass_variation=euclidean(3),  # sometimes use an evenly spaced rhythm
    chord_every=2,  # bars per chord
    melody=(
        at(8, resolve_to("root")),
    ),
    shape=1,        # motif offset or arpeggio pattern (0–3)
    bass_part="chord tones",
    center=7,       # position in the chosen scale
)


performance = Performance(
    tempo=(100, 124),
    modes=('harmonic_minor', 'minor', 'phrygian'),
    voices='goth',
    borrow_leads=('darkwave_lead_1', 'darkwave_lead_2'),
    borrow_basses=('post_punk_bass_2',),
    drums=rhythms.goth,
    effects=Effects(chorus=0.8, echo=0.65, reverb=0.7, saturation=0.6),
)
