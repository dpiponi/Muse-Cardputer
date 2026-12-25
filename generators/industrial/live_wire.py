"""EBM pulse with offbeat stabs and a running octave bass."""
from muse.performance import Metal, Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, require, resolve_to

# Four groups of four sixteenths per bar.
kick  = "x...x...x...x..."
snare = "....x.......x..."
steel = "..x...x...x...xx"

score = generator(
    name="Live Wire",
    approach="arpeggio",
    lead=".xx..xxx",
    bass="xxxxxxxx",
    chord_every=1,
    harmony=(require("no repeated chords"),),
    melody=(at(4, resolve_to("fifth")), at(8, resolve_to("root"))),
    shape=1,
    bass_part="driving",
    center=8,
)


performance = Performance(
    tempo=(112, 136),
    modes=('phrygian', 'minor', 'dorian'),
    voices=('berlin_school_lead_2', 'post_punk_bass_2'),
    borrow_leads=('darksynth_lead_2', 'post_punk_lead_1'),
    borrow_basses=('darksynth_bass_1', 'goth_bass_2'),
    drums=Metal(frequency=667.199492),
    effects=Effects(phaser=0.8, saturation=1, bass_drive=True),
)
