"""Night motif: a darkwave arrangement."""
from muse.song import Song, Theme
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, resolve_to

score = generator(
    name="Night motif",
    approach="motif",
    # Eight eighth-note steps, left to right: x = play, . = rest.
    lead="xx.xx.xx",
    bass=".x.x.x.x",
    chord_every=2,  # bars per chord
    melody=(
        at(8, resolve_to("root")),
    ),
    shape=2,        # motif offset or arpeggio pattern (0–3)
    bass_part="driving",
    center=7,       # position in the chosen scale
)


# Narrow, mostly stepwise phrases leave space for the offbeat bass.
song = Song(
    keys=('A', 'C', 'E', 'F#', 'G'),
    chord_lengths=(2, 2, 1),
    theme=Theme(starts=(2, 4, 5), endings=(0, 2, 4), max_step=1,
                leap_at=5, leap=(2, 3)),
    rhythms=(score.lead, '.x.xx..x', 'x..x.xx.', '.x.x.x.x'),
    forms=('AFAVA', 'ADBA', 'AVFA'),
)

performance = Performance(
    tempo=(104, 126),
    modes=('minor', 'harmonic_minor', 'phrygian'),
    voices='darkwave',
    effects=Effects(phaser=0.8, tremolo=0.65, saturation=0.6),
)
