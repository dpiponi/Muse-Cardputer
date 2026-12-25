"""Autechre influence. Broken chords against drifting seven and eleven step loops."""
from muse.performance import Breakbeat, Hit, Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, resolve_to

score = generator(
    name="Fault lattice",
    approach="arpeggio",
    lead="x.xx..x.",
    bass="x..x..x.",
    chord_every=1,
    melody=(
        at(8, resolve_to("root")),
    ),
    shape=3,
    bass_part="chord tones",
    center=8,
)


performance = Performance(
    tempo=(96, 128),
    modes=('dorian', 'lydian', 'minor'),
    voices=('berlin_school_lead_1', 'berlin_school_bass_1'),
    borrow_leads=('experimental_lead_1', 'chiptune_lead_2'),
    borrow_basses=('experimental_bass_0', 'darkwave_bass_2'),
    drums=Breakbeat(sweep=155, hits=(
        Hit("kick", (0,), .83),
        Hit("kick", (0,), .83, cycle=11, rotate="phrase"),
        Hit("hat", (2,), .15, cycle=7, rotate="seed"),
        Hit("hat", (5,), .055, cycle=7, rotate="seed"),
        Hit("snare", (3,), .55, cycle=13, rotate="seed"),
    )),
    effects=Effects(chorus=0.8, echo=0.65, reverb=0.7),
)
