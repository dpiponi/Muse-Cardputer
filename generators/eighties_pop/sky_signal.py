"""A Flock of Seagulls influence. A high flowing line over driving eighths."""
from muse.performance import Groove, Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, resolve_to

score = generator(
    name="Sky signal",
    approach="melody",
    lead="xxx.xx.x",
    bass="xxxxxx.x",
    chord_every=1,
    melody=(
        at(8, resolve_to("root")),
    ),
    shape=0,
    bass_part="driving",
    center=12,
)


performance = Performance(
    tempo=(108, 132),
    modes=('minor', 'dorian', 'major'),
    voices=('guitar_lead_2', 'post_punk_bass_1'),
    borrow_leads=('goth_lead_1', 'guitar_lead_0', "../../examples/starter/fm_brass.mood"),
    borrow_basses=('goth_bass_0', 'synthwave_bass_0'),
    drums=Groove(
        kick="x..xx...", snare="..x...x.", hats="oxoxoxox", sweep=82,
    ),
    effects=Effects(chorus=1, echo=0.65, reverb=0.7),
)
