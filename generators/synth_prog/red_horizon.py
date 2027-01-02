"""A slow, ominous build with big chords and half-time drums that erupt in fills."""
from generators.synth_prog import TOM_KIT
from muse.arrangement import generator
from muse.performance import Breakbeat, DrumSection, Effects, Hit, Pad, Performance, Swell
from muse.sections import Section, fragment, reverse, theme, transpose
from muse.song import Song, Theme

score = generator(
    name="Red Horizon", approach="arpeggio", lead="xx.x.xxx", bass="xxxxxxxx",
    chord_every=2, bass_part="root", center=9, shape=0,
)
horizon = Section("Distant line", bars=8, melody=fragment(theme, 4), attacks=4)
rise = Section("Slow ascent", bars=12, build=True, melody=transpose(theme, 2))
still = Section("Empty sky", bars=4, drums="off", bass="off", attacks=2)
open_up = Section("Red light", bars=16, melody=reverse(theme), add="xxxxxxxx")

source = Song(
    keys=("C", "D", "E", "F", "G"), chord_lengths=(2,),
    theme=Theme(starts=(0, 2, 4), endings=(0, 2, 4), max_step=2, leap_at=4, leap=(3, 4)),
    rhythms=(score.lead, "x.x.xxxx", "xx.xx.xx", "xxxx.xxx"),
    pulses=("r.......r..r....", "r..r....r.......", "r....r..r...o..."),
    forms=((horizon, rise, still, open_up), (horizon, open_up, still, rise, horizon),
           (rise, horizon, still, open_up)),
)

steady = DrumSection("Half time", 7, ((),))
flare = DrumSection("Flare", 1, (
    (Hit("snare", (13, 15, 18, 21), .43, ramp=.055),
     Hit("hat", (23, 25, 27, 29, 31), .48, ramp=.047)),
    (Hit("hat", (4, 10, 14, 18, 22), .6),
     Hit("snare", (24, 26, 27, 28, 30, 31), .37, ramp=.073)),
))

performance = Performance(
    tempo=(74, 91), modes=("minor", "harmonic_minor", "dorian"),
    voices=("../radiophonic/tape_tone.mood", "iron_bass.mood"),
    pad=Pad("dark_strings.mood", level=.19), pulse_bass=True,
    gains=(.38, .34), octave_lift=False, dynamics=Swell(16, 8, .69),
    drums=Breakbeat(phrase_bars=2, sweep=81, mix=.63, form=(steady, flare), hits=(
        Hit("kick", (0, 14, 24), .83), Hit("snare", (16,), .86),
        Hit("snare", (22, 30), .28, chance="step"),
        Hit("hat", (5, 11, 27), .33, chance="late"),
    )),
    kit=TOM_KIT,
    effects=Effects(echo=1, dotted=.82, echo_mix=.43, feedback=(.46, .64),
                    damping=.36, reverb=1, reverb_mix=.41),
)
