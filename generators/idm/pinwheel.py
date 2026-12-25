"""Aphex Twin influence. A wandering bell line over fast, chopped breaks."""
from muse.performance import Breakbeat, Hit, Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, resolve_to

score = generator(
    name="Pinwheel",
    approach="melody",
    lead="xx.x.xxx",
    bass="x.xx.x.x",
    chord_every=1,
    melody=(
        at(8, resolve_to("root")),
    ),
    shape=0,
    bass_part="driving",
    center=10,
)


performance = Performance(
    tempo=(96, 128),
    modes=('dorian', 'lydian', 'minor'),
    voices=('ambient_lead_1', 'darkwave_bass_2'),
    borrow_leads=('experimental_lead_0', 'progressive_techno_lead_0', "../../examples/starter/fm_marimba.mood"),
    borrow_basses=('experimental_bass_1', 'chiptune_bass_2'),
    drums=Breakbeat(hits=(
        Hit("kick", (0, 12, 18), .84),
        Hit("kick", (26,), .84, chance="early"),
        Hit("kick", (28,), .84, chance="late"),
        Hit("hat", (0,), .039, cycle=1, chance="step"),
        Hit("hat", (2,), .105, cycle=4),
        Hit("snare", (8, 24), .85),
        Hit("snare", (7,), .24, cycle=8, chance="step"),
        Hit("snare", (28, 29, 30, 31), .18, ramp=.12, every=2),
    )),
    effects=Effects(chorus=0.8, echo=0.65, reverb=0.7),
)
