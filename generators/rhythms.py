"""Shared eighth-note parts. A space between bars is only for the reader."""
from muse.performance import Groove

goth = Groove(
    kick="x...x..." "x...x..x",
    snare="..x...x.",
    hats="oxoxoxox", hat_level=.07, soft_hat=.04,
)

trance = Groove(
    kick="x.x.x.x.",
    hats=".x.x.x.x", hat_level=.12,
    duck=True, mix=1,
)

disco = Groove(
    kick="x.x.x.x.",
    snare="..x...x.",
    hats=".x.x.x.x",
)
