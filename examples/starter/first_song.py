"""Lanterns. Try changing just one line, then listen again with the same seed."""
from muse.arrangement import generator
from muse.constraints import at, avoid, resolve_to
from muse.performance import Effects, Groove, Performance
from muse.song import Song, Theme, WrittenTheme

# Eight positions per bar. An x starts a note and a dot leaves space.
score = generator(
    name="Lanterns", approach="motif",
    lead="x..xx.x.", bass="x.x.x.x.",
    chord_every=1, bass_part="driving",
    center=7, shape=0,
    harmony=(avoid("repeated chords"),),
    melody=(at(4, resolve_to("fifth")), at(8, resolve_to("root"))),
)

# The seed picks a key, a rhythm and a form. Each letter lasts eight bars.
# A states the theme, B answers, L lifts it, D strips it back.
source = Song(
    keys=("A", "C", "D", "G"),
    chord_lengths=(1,),
    # Or replace the next line with a hook of your own, for example
    # theme=WrittenTheme((0, 2, 4, 5, 4, (2, 3), 1, 0)),
    theme=Theme(starts=(0, 2, 4), leap_at=3, leap=(3, 4), endings=(0, 4)),
    rhythms=(score.lead, ".xx..x.x", "x.x..xx."),
    forms=("ABLD", "ADAL"),
)

# Run python3 tools/song.py --voices to find other instrument pairs.
performance = Performance(
    tempo=(106, 118),
    modes=("minor", "dorian", "major"),
    voices=("synthwave_lead_2", "berlin_school_bass_2"),
    drums=Groove(kick="x...x...", snare="..x...x.", hats="oxoxoxox"),
    effects=Effects(chorus=.6, echo=.5),
)
