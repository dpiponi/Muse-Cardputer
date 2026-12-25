"""Two-Part Invention. The plucked answer fills the gaps in the organ subject."""
from muse.song import Song, Theme
from muse.performance import Performance
from muse.arrangement import BassCosts, generator
from muse.constraints import at, maximum_leap, prefer, resolve_to

score = generator(
    name="Two-Part Invention",
    approach="motif",
    # Eight eighth-note steps, left to right: x = play, . = rest.
    lead="xx.xx.xx",
    # The bass also attacks in the subject's rests. Choose its anchor beats.
    bass="x...x.x.",
    bass_variation="x.x.x...",
    chord_every=1,  # bars per chord
    harmony=(
        prefer("descending fifths"),
    ),
    melody=(
        maximum_leap(5), prefer("stepwise motion"),
        at(8, resolve_to("root")),
    ),
    shape=0,        # motif offset or arpeggio pattern (0–3)
    bass_part="contrary answer",
    center=8,       # position in the chosen scale
)


# Stepwise subjects with a single skip, inversion and sequence.
song = Song(
    keys=('A', 'C', 'D', 'E', 'G'),
    chord_lengths=(1, 1, 2),
    theme=Theme(starts=(0, 2, 4), endings=(0, 2, 4), max_step=1,
                leap_at=4, leap=(2, 3)),
    rhythms=(score.lead, 'xxx.xx.x', 'x.x.xxxx', 'xxxxxxxx'),
    forms=('ABAVA', 'ARABA', 'AVBLA'),
)

# Each semitone of bass travel costs one point. These penalties add to it.
voice_leading = BassCosts(
    centre=49, separation=3, variation=8,
    leap_after=7, leap=9, repeat=14,
    similar=16, parallel_perfect=35, perfect=3, dissonance=9,
)

performance = Performance(
    tempo=(98, 122),
    modes=('harmonic_minor', 'major', 'minor'),
    voices=("baroque_lead_2", "baroque_bass_1"),
    borrow_leads=('baroque_lead_1',),
    borrow_basses=('baroque_bass_2',),
)
