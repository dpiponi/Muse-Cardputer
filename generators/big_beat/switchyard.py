"""Chemical Brothers influence. A filter riff turns inside out over a rolling break."""
from muse.arrangement import generator
from muse.constraints import at, prefer, resolve_to
from muse.performance import Breakbeat, Hit, Kit, Effects, Performance
from muse.sections import Section, theme, fragment, reverse, transpose
from muse.song import Song, Theme

score = generator(
    name="Switchyard", approach="motif", lead="x.xx..x.", bass="xxxxxxxx",
    bass_part="root", center=6, shape=0, chord_every=2,
    harmony=(prefer("repeated chords"),), melody=(at(8, resolve_to("root")),),
)

hook = Section("Loop", bars=8)
flip = Section("Flip", bars=4, melody=reverse(theme), shift=1)
drums = Section("Break", bars=2, keep="........")
wind = Section("Wind up", bars=4, build=True, melody=fragment(theme, 3), add=".x.x.x.x")
lift = Section("Lift", bars=8, melody=transpose(theme, 3), add="....x..x")

song = Song(
    keys=("A", "C", "D", "E", "G"), chord_lengths=(2, 1, 2),
    theme=Theme(starts=(0, 2), leap_at=4, leap=(3, 4), endings=(0, 4)),
    rhythms=(score.lead, "xx..x.xx", "x..xx.x.", "x.x..xxx"),
    pulses=("r..r..o.r.r..r..", "r.r..r..r..o..r.", "r..o.r..r.r..o.r"),
    forms=((hook, flip, drums, wind, lift), (wind, hook, flip, lift, drums, hook),
           (hook, drums, hook, wind, flip, lift)),
)

performance = Performance(
    tempo=(123, 132), modes=("minor", "dorian", "mixolydian"),
    voices=("squelch.mood", "berlin_school_bass_1"),
    borrow_basses=("trance_bass_1", "synthwave_bass_2"),
    pulse_bass=True, octave_lift=False,
    drums=Breakbeat(mix=.76, sweep=123, hits=(
        Hit("kick", (0, 12, 18, 22), .95),
        Hit("kick", (29,), .63, chance="phrase"),
        Hit("snare", (8, 24), .94),
        Hit("snare", (7, 15, 26), .22, chance="step"),
        Hit("snare", (28, 30, 31), .38, ramp=.15, every=4),
        Hit("hat", (0, 4), .105, cycle=8),
        Hit("hat", (2, 6), .059, cycle=8, chance="step"),
    )),
    kit=Kit(snare="crack.mood"),
    effects=Effects(phaser=1, slow_sweep=True, echo=.55, echo_mix=.19, dotted=.8),
)
