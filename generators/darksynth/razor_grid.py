"""Industrial electro. A clipped saw riff cuts across the backbeat."""
from muse.arrangement import generator
from muse.constraints import at, prefer, resolve_to
from muse.performance import Effects, Performance
from muse.song import Song, Theme

score = generator(
    name="Razor Grid", approach="arpeggio",
    lead="xx.x.xx.", bass="x.xx..xx", chord_every=1,
    harmony=(prefer("repeated chords"),),
    melody=(at(4, resolve_to("fifth")), at(8, resolve_to("root"))),
    shape=3, bass_part="chord tones", center=6,
)

song = Song(
    theme=Theme(starts=(0, 1, 3), leap_at=5, leap=(3, 5), endings=(0, 1, 4)),
    keys=("A", "B", "C", "D", "E", "G"),
    chord_lengths=(1, 2),
    rhythms=(score.lead, "x.xx.x.x", ".xxx..xx", "xx..xx.x", "x.x.xx.x"),
    # Fragment the riff, rotate it, then bring the full pattern back.
    forms=("FARVAD", "ACRDB", "AVFBRA"),
)

performance = Performance(
    tempo=(120, 137), modes=("harmonic_minor", "minor", "phrygian"),
    voices=("darksynth_lead_2", "darksynth_bass_2"),
    borrow_leads=('berlin_school_lead_2', 'darksynth_lead_0'),
    borrow_basses=('darksynth_bass_1', 'post_punk_bass_2'),
    drums="pattern", kick="x..x..x.x....x..", snare="....x.......x...",
    hats="..x..x.x..xx..x.", snare_fill="..........x...xx", swing=54, sweep=115,
    effects=Effects(phaser=.45, echo=.4, echo_mix=.2, saturation=.55),
)
