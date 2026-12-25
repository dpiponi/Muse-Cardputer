"""Depeche Mode influence. Glassy broken chords answer a syncopated bass."""
from generators import rhythms
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, resolve_to

score = generator(
    name="Chrome bells",
    approach="arpeggio",
    lead=".xx.x.xx",
    bass="x..x.xx.",
    chord_every=1,
    melody=(
        at(8, resolve_to("root")),
    ),
    shape=1,
    bass_part="chord tones",
    center=8,
)


performance = Performance(
    tempo=(108, 132),
    modes=('minor', 'dorian', 'major'),
    voices=('synthwave_lead_2', 'synthwave_bass_0'),
    borrow_leads=('ambient_lead_1', 'berlin_school_lead_1', "../../examples/starter/fm_bell.mood"),
    borrow_basses=('berlin_school_bass_2', 'synthwave_bass_2'),
    drums=rhythms.disco,
    effects=Effects(chorus=0.8, echo=0.65, reverb=0.7),
)
