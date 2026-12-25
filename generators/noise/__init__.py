"""Noise pieces with a continuous musical signal underneath."""
import muse


@muse.music_rule
def interference(state):
    """One decision per bar. Clear the air at the cadence."""
    bar, previous = state
    density = choose(range(4))
    assert abs(density - previous) <= 1
    assert bar != 0 or density == 0
    assert bar != 4 or density == 3
    assert bar != 7 or density == 0
    return ((bar + 1) % 8, density), density
