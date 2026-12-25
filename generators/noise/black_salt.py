"""Coil influence. A recurring bell figure over a low, uneven procession."""
from muse.song import Song, Theme
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, prefer, resolve_to

score = generator(
    name="Black Salt",
    approach="motif",
    lead="x..xx..x",
    bass="x..x..x.",
    chord_every=2,
    harmony=(prefer("repeated chords"),),
    melody=(at(4, resolve_to("fifth")), at(8, resolve_to("root"))),
    shape=2,
    bass_part="root",
    center=7,
)


# A sparse, slowly shifting figure underneath the interference.
song = Song(
    keys=('A', 'B', 'D', 'E', 'G'),
    chord_lengths=(2, 2),
    theme=Theme(starts=(0, 2, 4), endings=(0, 2), max_step=2,
                leap_at=4, leap=(2, 3)),
    rhythms=(score.lead, 'x...x...', '.x...x.x', 'x..x....'),
    forms=('AFVFA', 'ADBA', 'AAFRA'),
)

performance = Performance(
    tempo=(84, 120),
    modes=('minor', 'dorian', 'phrygian'),
    voices=('ambient_lead_1', 'space_rock_bass_2'),
    borrow_leads=('hip_hop_lead_0', 'experimental_lead_2'),
    borrow_basses=('space_rock_bass_1', 'goth_bass_1'),
    noise='ritual',
    effects=Effects(reverb=1),
)
