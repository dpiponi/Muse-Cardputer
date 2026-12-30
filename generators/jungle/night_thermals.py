"""Atmospheric jungle. Airy chords float over a quick, light break."""
from muse.arrangement import generator
from muse.performance import Breakbeat, Effects, Hit, Kit, Pad, Performance
from muse.sections import Section, fragment, reverse, theme, transpose
from muse.song import Song, Theme

score = generator(
    name="Night Thermals", approach="melody", lead="x..x....", bass="x....x..",
    chord_every=2, bass_part="root", center=12, shape=0,
)
mist = Section("Mist", bars=4, drums="off", attacks=3)
flight = Section("Full flight", bars=8, melody=fragment(theme, 5))
float_down = Section("Suspension", bars=4, drums="kick", melody=reverse(theme), attacks=2)
rise = Section("Rise", bars=8, melody=transpose(theme, 2), add="......x.")

source = Song(
    keys=("C", "D", "F", "G"), chord_lengths=(2, 2, 1),
    theme=Theme(starts=(0, 2, 4), endings=(0, 2, 4), max_step=2, leap_at=4, leap=(3, 4)),
    rhythms=(score.lead, "x....x..", "..x...x."),
    forms=((mist, flight, float_down, rise), (rise, mist, float_down, flight), (flight, mist, rise, float_down)),
)

performance = Performance(
    tempo=(162, 174), modes=("lydian", "dorian", "major"),
    voices=("../../examples/starter/fm_marimba.mood", "../dub/belly.mood"),
    pad=Pad("../synthwave/afterglow.mood", level=.105, voicing="seventh"),
    octave_lift=False, gains=(.32, .27),
    drums=Breakbeat(phrase_bars=2, sweep=96, mix=.56, hits=(
        Hit("kick", (0, 14, 20), .78),
        Hit("kick", (28,), .55, chance="phrase"),
        Hit("snare", (8, 24), .78),
        Hit("snare", (10, 18, 27, 31), .29),
        Hit("snare", (4, 22), .33, chance="step"),
        Hit("hat", (0, 2), .073, cycle=4),
        Hit("hat", (6,), .15, cycle=8),
    )),
    kit=Kit(snare="../kits/relay_snare.mood"),
    effects=Effects(route="lead", reverb=1, reverb_mix=.44, echo=1, dotted=.75,
                    echo_mix=.31, feedback=(.39, .58)),
)
