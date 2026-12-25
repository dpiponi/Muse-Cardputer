"""Broken kick with a displaced metallic answer and clipped, angular melody."""
from muse.performance import Metal, Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, avoid, resolve_to

# Four groups of four sixteenths per bar.
kick  = "x..x...x.x....x."
snare = "....x......x.x.."
steel = "x..x..x..x..x..."

score = generator(
    name="Scrap Logic",
    approach="melody",
    lead="x.xx..x.",
    bass="x...xx.x",
    chord_every=1,
    harmony=(avoid("repeated chords"),),
    melody=(at(4, resolve_to("fifth")), at(8, resolve_to("root"))),
    shape=1,
    bass_part="chord tones",
    center=9,
)


performance = Performance(
    tempo=(112, 136),
    modes=('phrygian', 'minor', 'dorian'),
    voices=('chiptune_lead_2', 'berlin_school_bass_1'),
    borrow_leads=('hip_hop_lead_1', 'experimental_lead_1'),
    borrow_basses=('post_punk_bass_2', 'darksynth_bass_2', "../../examples/starter/fm_bass.mood"),
    drums=Metal(frequency=790.134072, rotate=True),
    effects=Effects(phaser=0.8, saturation=1, bass_drive=True),
)
