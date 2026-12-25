"""UK grime. Short metallic calls leave space for a square bass reply."""
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, avoid, resolve_to


def contour(bar, step):
    call = (0, 0, 0, 7, 0, 0, 2, 5)
    reply = (5, 0, 0, -2, 0, 0, 7, 4)
    return (reply if bar % 4 >= 2 else call)[step]


score = generator(
    name="Cold Aerial",
    approach="arpeggio",
    lead="x..x..xx",
    bass="..x.xx..",
    chord_every=1,
    harmony=(avoid("repeated chords"),),
    melody=(at(4, resolve_to("third")), at(8, resolve_to("root"))),
    shape=0,
    bass_part="root",
    center=7,
)


def entries(bar):
    return "x..xxx.." if bar % 4 == 3 else "xxxxxxxx"


performance = Performance(
    tempo=(136, 144),
    modes=('phrygian', 'harmonic_minor', 'minor'),
    voices=('hip_hop_lead_1', 'hip_hop_bass_1'),
    borrow_leads=('chiptune_lead_1', 'darksynth_lead_1'),
    borrow_basses=('chiptune_bass_1', 'darkwave_bass_2'),
    octave_lift=False,
    variation='two bars',
    drums='pattern',
    kick='x......x..x.....',
    snare='........x.......',
    hats='...x..x....x..x.',
    kick_fill='...............x',
    snare_fill='.............x..',
    sweep=130,
    hat_levels=(0.095, 0.095),
    effects=Effects(reverb=1),
)
