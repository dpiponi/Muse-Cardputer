"""Chip motif: a chiptune arrangement."""
from muse.song import Song, Theme
from muse.performance import Performance
from muse.arrangement import generator
from muse.constraints import at, resolve_to

score = generator(
    name="Chip motif",
    approach="motif",
    # Eight eighth-note steps, left to right: x = play, . = rest.
    lead="xx.xx.xx",
    bass=".x.x.x.x",
    chord_every=1,  # bars per chord
    melody=(
        at(8, resolve_to("root")),
    ),
    shape=2,        # motif offset or arpeggio pattern (0–3)
    bass_part="chord tones",
    center=9,       # position in the chosen scale
)


# Wide arcade leaps and a short repeated tag.
song = Song(
    keys=('C', 'D', 'E', 'G', 'A'),
    chord_lengths=(1, 1, 2),
    theme=Theme(starts=(0, 4, 7), endings=(0, 4, 7), max_step=3,
                leap_at=2, leap=(4, 5, 7)),
    rhythms=(score.lead, 'x.xxxxxx', 'xxx.x.xx', 'xxxx.x..'),
    forms=('ALBFA', 'AFLBA', 'ABLRA'),
)

performance = Performance(
    tempo=(138, 162),
    modes=('major', 'mixolydian', 'dorian'),
    voices='chiptune',
    borrow_leads=('darkwave_lead_1',),
    borrow_basses=('experimental_bass_1',),
)
