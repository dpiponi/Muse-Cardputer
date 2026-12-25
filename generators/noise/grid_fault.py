"""Pan Sonic influence. A dry stepped pulse under gated electrical impacts."""
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, avoid, resolve_to

score = generator(
    name="Grid Fault",
    approach="arpeggio",
    lead="xx.x.xx.",
    bass="x.x..x.x",
    chord_every=1,
    harmony=(avoid("repeated chords"),),
    melody=(at(4, resolve_to("fifth")), at(8, resolve_to("root"))),
    shape=2,
    bass_part="chord tones",
    center=6,
)


performance = Performance(
    tempo=(84, 120),
    modes=('minor', 'dorian', 'phrygian'),
    voices=('berlin_school_lead_1', 'post_punk_bass_2'),
    borrow_leads=('hip_hop_lead_1', 'chiptune_lead_2'),
    borrow_basses=('darksynth_bass_2', 'darkwave_bass_2'),
    noise='static',
    effects=Effects(reverb=1),
)
