"""Fennesz influence. A slowly turning melody heard through fraying repeats."""
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, prefer, resolve_to

score = generator(
    name="Sun Bleed",
    approach="melody",
    lead="x.xx.x.x",
    bass="x...x...",
    chord_every=2,
    harmony=(prefer("descending fifths"),),
    melody=(at(4, resolve_to("third")), at(8, resolve_to("root"))),
    shape=2,
    bass_part="root",
    center=10,
)


performance = Performance(
    tempo=(84, 120),
    modes=('minor', 'dorian', 'phrygian'),
    voices=('goth_lead_1', 'film_bass_1'),
    borrow_leads=('ambient_lead_2', 'space_rock_lead_2'),
    borrow_basses=('ambient_bass_1', 'space_rock_bass_2'),
    noise='wash',
    effects=Effects(reverb=1),
)
