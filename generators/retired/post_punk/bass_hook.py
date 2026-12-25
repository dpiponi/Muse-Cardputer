"""Bass Hook. A high picked descent with short, distant electric answers."""
from muse.performance import Groove, Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, avoid, chord, resolve_to

# Scale steps above the chord root. Each descent lands on the low root
# at the start of the answer bar. Strong beats use the root or fifth.
descents = (
    (7, 6, 5, 5, 4, 3, 2, 1),
    (7, 7, 6, 5, 4, 3, 2, 1),
    (7, 6, 5, 4, 4, 3, 2, 1),
)
answers = (
    (0, 0, 2, 3, 4, 4, 3, 2),
    (0, 2, 4, 5, 4, 3, 2, 0),
    (0, 0, 0, 2, 4, 5, 6, 7),
)

score = generator(
    name="Bass Hook",
    approach="motif",
    lead="...xx..x",
    bass="xxxxxxxx",
    chord_every=2,
    harmony=(avoid("repeated chords"), at(3, chord(1))),
    melody=(at(8, resolve_to("root")),),
    shape=0,
    bass_part="root",
    center=11,
)


performance = Performance(
    tempo=(118, 142),
    modes=('minor', 'dorian', 'phrygian'),
    voices=('post_punk_lead_1', 'post_punk_bass_1'),
    bass_runs=True,
    drums=Groove(
        kick= "x...x..." "x..xx..." "x...x..." "x..xx..x",
        snare="..x...x." "..x...x." "..x...x." "..x..ox.",
        hats="oxoxoxox", kick_level=.84, snare_level=.93, hat_level=.085, sweep=72,
    ),
    effects=Effects(chorus=0.8, tremolo=0.65, tremolo_beats=1, saturation=0.6, bass_drive=True),
)
