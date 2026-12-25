"""Leftfield influence. Dub stabs, shifting percussion and bass dropouts."""
from muse.arrangement import generator, euclidean
from muse.constraints import at, maximum_leap, resolve_to
from muse.performance import Breakbeat, Hit, Effects, Performance
from muse.sections import Section, theme, invert, fragment
from muse.song import Song, Theme

score = generator(
    name="Tidal Lock", approach="melody", lead=".x..x..x", bass="x..x..x.",
    bass_variation=euclidean(3, 8, rotate=1), chord_every=2,
    shape=0, center=7, bass_part="driving",
    melody=(maximum_leap(5), at(8, resolve_to("root"))),
)

skank = Section("Offbeat", bars=8)
dub = Section("Dub", bars=4, attacks=1, melody=fragment(theme, 3))
cut = Section("Cut", bars=2, drums="off", bass="off", shift=1)
undertow = Section("Undertow", bars=6, melody=invert(theme), shift=3)
drift = Section("Drift", bars=4, drums="kick", build=True)

song = Song(
    keys=("A", "C", "D", "Eb", "G"), chord_lengths=(2, 1, 2),
    theme=Theme(starts=(1, 2, 4), leap_at=3, leap=(2, 3), endings=(0, 2, 4)),
    rhythms=(score.lead, ".x.x..x.", ".x..xx.x", "x..x.x.."),
    forms=((skank, dub, cut, undertow, drift, skank),
           (undertow, skank, cut, dub, drift),
           (skank, drift, dub, undertow, cut, dub, skank)),
)

performance = Performance(
    tempo=(105, 121), modes=("dorian", "mixolydian", "minor"),
    voices=("progressive_techno_lead_2", "synthwave_bass_1"),
    borrow_leads=('../ambient/harbour_organ.mood', 'darkwave_lead_1'),
    borrow_basses=('../ambient/deep_water.mood', 'trance_bass_2'),
    drums=Breakbeat(sweep=68, hits=(
        Hit("kick", (0, 12, 20), .91),
        Hit("kick", (27,), .58, chance="phrase"),
        Hit("snare", (8, 24), .87),
        Hit("snare", (6, 29), .27, chance="step"),
        Hit("hat", (2, 7), .065, cycle=11, rotate="phrase"),
        Hit("hat", (4,), .11, cycle=8),
    )),
    effects=Effects(echo=1, dotted=.75, echo_mix=.39, reverb=.85, phaser=.4),
)
