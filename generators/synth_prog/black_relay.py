"""A repeating synth cell gains weight while the drummer pushes against it."""
from generators.synth_prog import LIVE_SNARE
from muse.arrangement import generator
from muse.constraints import prefer
from muse.performance import Breakbeat, EchoBend, Effects, Hit, Pad, Performance, Swell
from muse.sections import Section, fragment, invert, theme, transpose
from muse.song import Song, Theme

score = generator(
    name="Black Relay", approach="motif", lead="xxxxxxxx", bass="xxxxxxxx",
    chord_every=2, bass_part="root", center=8, shape=2,
    harmony=(prefer("repeated chords"),),
)
clock = Section("Clock", bars=12, melody=fragment(theme, 5))
answer = Section("Countercurrent", bars=8, melody=invert(theme), shift=1)
withdraw = Section("Withdraw", bars=4, drums="off", attacks=3, bass="roots")
surge = Section("Surge", bars=12, melody=transpose(theme, 2), add="xxxxxxxx")

source = Song(
    keys=("C", "D", "E", "F", "G"), chord_lengths=(2, 2, 1),
    theme=Theme(starts=(0, 1, 4), endings=(0, 2, 4), max_step=2, leap_at=5, leap=(3, 4)),
    rhythms=(score.lead, "xxx.xxxx", "x.xxxxxx", "xxxx.xxx"),
    pulses=("r.r.r...r.r.r...", "r..r..r.r..r..o.", "r.r..r..r.r..r.o"),
    forms=((clock, answer, withdraw, surge), (clock, surge, withdraw, answer, clock),
           (answer, clock, withdraw, surge, answer)),
)

performance = Performance(
    tempo=(101, 118), modes=("minor", "phrygian", "harmonic_minor"),
    voices=("../berlin_school/amber.mood", "iron_bass.mood"),
    pad=Pad("dark_strings.mood", level=.13, bars="..xxxxxx"),
    pulse_bass=True, octave_lift=False, gains=(.42, .33), dynamics=Swell(12, 8, .74),
    drums=Breakbeat(phrase_bars=2, sweep=91, mix=.65, hits=(
        Hit("kick", (0, 13, 16, 22), .87),
        Hit("kick", (6, 29), .66, chance="phrase"),
        Hit("snare", (8, 24), .91),
        Hit("snare", (11, 19, 26), .28, chance="step"),
        Hit("snare", (25, 27, 28, 30, 31), .35, every=8, ramp=.09),
        Hit("hat", (0, 4), .12, cycle=8),
        Hit("hat", (6,), .061, cycle=8, chance="late"),
    )),
    kit=LIVE_SNARE,
    effects=Effects(echo=1, dotted=.74, echo_mix=.38, feedback=(.42, .59),
                    damping=.39, reverb=1, reverb_mix=.28,
                    bend=EchoBend(amount=-.14, every=12)),
)
