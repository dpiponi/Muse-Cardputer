"""A faster laser barrage with clipped arpeggios and double-time octaves."""
from generators.space_disco import LASER_KIT, disco_drums
from muse.arrangement import generator
from muse.performance import EchoBend, Effects, Hit, Pad, Performance
from muse.sections import Section, fragment, invert, reverse, theme
from muse.song import Song, Theme

score = generator(
    name="Laser Parade", approach="arpeggio", lead="xx.xxx.x", bass="xxxxxxxx",
    chord_every=1, bass_part="root", center=9, shape=3,
)
charge = Section("Charge", bars=6, melody=fragment(theme, 4))
volley = Section("Volley", bars=8, melody=invert(theme), bass="double", add="...x...x")
reset = Section("Rearm", bars=4, melody=reverse(theme), attacks=3, bass="roots")
finale = Section("Final volley", bars=8, add="xxxxxxxx", bass="double")

source = Song(
    keys=("D", "E", "F", "G", "A"),
    chord_lengths=(1, 2),
    theme=Theme(starts=(0, 2, 4), endings=(0, 2, 4), max_step=2, leap_at=3, leap=(3, 4)),
    rhythms=(score.lead, "x.xxx.xx", "xxx.x.xx", "xxxx.xxx"),
    pulses=("r.o.r.oor.o.r.oo", "r..or..or.o.r.o.", "r.o.r.o.r..or.oo"),
    forms=((charge, volley, reset, finale), (volley, reset, charge, finale),
           (charge, finale, reset, volley, finale)),
)

performance = Performance(
    tempo=(128, 138), modes=("minor", "dorian", "mixolydian"),
    voices=("../berlin_school/rotor.mood", "octave_bass.mood"),
    pad=Pad("disco_strings.mood", level=.15, bars="xx..xxxx"),
    pulse_bass=True, gains=(.42, .28), octave_lift=False,
    drums=disco_drums(
        Hit("hat", (4, 18, 27), .28), Hit("hat", (11, 22, 30), .37, chance="step"),
        Hit("hat", (24, 26, 28, 30), .25, every=4, ramp=.07), mix=.62,
    ),
    kit=LASER_KIT,
    effects=Effects(route="drums", echo=1, echo_mix=.31, feedback=(.33, .46),
                    damping=.47, bend=EchoBend(amount=-.18, every=8)),
)
