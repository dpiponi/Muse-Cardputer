"""Darkside jungle. Spare stabs, a detuned Reese bass, and restless snare cuts."""
from muse.arrangement import generator
from muse.constraints import at, resolve_to
from muse.performance import Breakbeat, Effects, Hit, Kit, Performance
from muse.sections import Section, fragment, invert, theme
from muse.song import Song, Theme

score = generator(
    name="Black Canopy", approach="motif", lead="x..x..x.", bass="x...x...",
    chord_every=2, bass_part="root", center=8, shape=1,
    melody=(at(8, resolve_to("root")),),
)
shadow = Section("Shadows", bars=4, drums="kick", attacks=2)
cut = Section("Full break", bars=8, melody=fragment(theme, 4))
drop = Section("Reese alone", bars=2, drums="off", keep="........")
answer = Section("Cut and answer", bars=8, shift=1, melody=invert(theme), add=".....x..")

source = Song(
    keys=("D", "E", "F", "G"), chord_lengths=(2,),
    theme=Theme(starts=(0, 1, 4), endings=(0, 2, 4), max_step=2, leap_at=3, leap=(3, 4)),
    rhythms=(score.lead, "x....x.x", "..x.x..x"),
    forms=((shadow, cut, drop, answer), (answer, shadow, drop, cut, answer), (cut, drop, answer, shadow)),
)

performance = Performance(
    tempo=(168, 180), modes=("phrygian", "minor", "harmonic_minor"),
    voices=("../big_beat/bullhorn.mood", "reese.mood"),
    octave_lift=False, gains=(.26, .23),
    drums=Breakbeat(phrase_bars=2, sweep=115, mix=.69, hits=(
        Hit("kick", (0, 7, 19), .84),
        Hit("kick", (25, 30), .68, chance="early"),
        Hit("kick", (12, 27), .72, chance="late"),
        Hit("snare", (8, 22), .93),
        Hit("snare", (11, 17, 26), .32),
        Hit("snare", (28, 29, 31), .39, every=4, ramp=.12),
        Hit("hat", (0, 4, 6), .11, cycle=8),
    )),
    kit=Kit(snare="../big_beat/crack.mood"),
    effects=Effects(route="lead", reverb=1, reverb_mix=.37, echo=.62, echo_mix=.24),
)
