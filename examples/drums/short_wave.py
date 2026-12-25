"""Compare the brush on the backbeat with the quiet strokes between beats."""
from dataclasses import replace
from examples.starter.first_song import score, song, performance
from muse.performance import Breakbeat, Hit, Kit, Effects

score = replace(score, name="Short Wave")
performance = replace(
    performance,
    drums=Breakbeat(hits=(
        Hit("kick", (0, 14, 20), .74),
        Hit("snare", (8, 24), .82),
        Hit("snare", (7, 19, 27), .22),
        Hit("hat", (2, 6), .085, cycle=8),
    )),
    kit=Kit(snare="brush.mood"),
    effects=Effects(route="drums", patch="radio.mood",
                    order=("patch", "echo"), echo=1, echo_mix=.36,
                    feedback=(.26, .4), mix=.72),
)
