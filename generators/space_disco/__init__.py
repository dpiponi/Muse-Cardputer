"""Shared four-on-the-floor kit for the Space Disco scores."""
from muse.performance import Breakbeat, Hit, Kit


def disco_drums(*laser_hits, mix=.58):
    return Breakbeat(sweep=94, mix=mix, hits=(
        Hit("kick", (0, 8, 16, 24), .86),
        Hit("snare", (8, 24), .72),
        Hit("snare", (29, 31), .34, every=4, ramp=.13),
        *laser_hits,
    ))


LASER_KIT = Kit(hat="laser.mood")
