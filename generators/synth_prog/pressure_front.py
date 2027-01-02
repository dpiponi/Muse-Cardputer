"""A drum pattern in seven crosses a synth clock in four, then breaks into rolls."""
from generators.synth_prog import TOM_KIT
from muse.arrangement import generator
from muse.performance import Breakbeat, DrumSection, Effects, Hit, Pad, Performance
from muse.sections import Section, fragment, reverse, theme, transpose
from muse.song import Song, Theme

score = generator(
    name="Pressure Front", approach="arpeggio", lead="xxx.xxxx", bass="xxxxxxxx",
    chord_every=2, bass_part="driving", center=7, shape=2,
)
push = Section("Crosscurrent", bars=14, melody=fragment(theme, 4))
shear = Section("Shear", bars=7, melody=reverse(theme), shift=3)
eye = Section("Eye of the storm", bars=4, drums="kick", attacks=2, bass="off")
returning = Section("Full pressure", bars=14, melody=transpose(theme, 2), add="xxxxxxxx")

source = Song(
    keys=("C", "D", "E", "F", "G"), chord_lengths=(2, 2, 1),
    theme=Theme(starts=(0, 2, 4), endings=(0, 2, 4), max_step=2, leap_at=3, leap=(3, 4)),
    rhythms=(score.lead, "xxxx.xxx", "xx.xxxxx", "x.xxxxxx"),
    forms=((push, shear, eye, returning), (shear, push, eye, returning, shear),
           (returning, push, eye, shear)),
)

run = DrumSection("Crossing beat", 10, ((),))
rolls = DrumSection("Kit breaks loose", 2, (
    (Hit("snare", (3, 6, 9, 12, 14, 16), .51, ramp=.02),
     Hit("hat", (18, 21, 24, 26, 28, 30), .42, ramp=.038)),
    (Hit("hat", (2, 5, 8, 12, 15, 19), .56),
     Hit("snare", (20, 22, 24, 26, 27, 29, 31), .39, ramp=.046)),
    (Hit("snare", (4, 7, 10, 13, 17, 20, 23, 26, 29), .68),
     Hit("hat", (3, 11, 15, 21, 25, 28, 30, 31), .64)),
))

performance = Performance(
    tempo=(114, 130), modes=("phrygian", "minor", "dorian"),
    voices=("../berlin_school/rotor.mood", "iron_bass.mood"),
    pad=Pad("dark_strings.mood", level=.10, bars="..xx..xx"),
    octave_lift=False, gains=(.39, .30),
    drums=Breakbeat(sweep=104, mix=.64, form=(run, rolls), hits=(
        Hit("kick", (0, 8, 16, 22), .84, cycle=28),
        Hit("snare", (4, 12, 24), .84, cycle=28),
        Hit("hat", (19, 26), .43, cycle=28),
    )),
    kit=TOM_KIT,
    effects=Effects(echo=.92, dotted=.68, echo_mix=.31, feedback=(.35, .53),
                    phaser=.73, slow_sweep=True, reverb=1, reverb_mix=.24),
)
