"""A bright four-on-the-floor launch with octave bass and sweeping strings."""
from generators.space_disco import LASER_KIT, disco_drums
from muse.arrangement import generator
from muse.performance import Effects, Hit, Pad, Performance
from muse.sections import Section, fragment, theme, transpose
from muse.song import Song, Theme

score = generator(
    name="Mirrorball Orbit", approach="arpeggio", lead="xxxxxxxx", bass="xxxxxxxx",
    chord_every=1, bass_part="root", center=10, shape=2,
)
launch = Section("Launch", bars=8, melody=fragment(theme, 5))
orbit = Section("Full orbit", bars=8, melody=transpose(theme, 2), bass="double")
blackout = Section("Blackout", bars=4, drums="kick", attacks=2, bass="roots")
returning = Section("On the floor", bars=8, add="xxxxxxxx")

source = Song(
    keys=("C", "D", "E", "F", "G"),
    chord_lengths=(1, 1, 2),
    theme=Theme(starts=(0, 2, 4), endings=(0, 2, 4), max_step=2, leap_at=4, leap=(3, 4)),
    rhythms=(score.lead, "xxx.xxxx", "x.xxxxxx", "xx.x.xxx"),
    pulses=("r.o.r.o.r.o.r.o.", "r..or.o.r..or.o.", "r.o.r..or.o.r..o"),
    forms=((launch, orbit, blackout, returning), (orbit, launch, blackout, orbit, returning),
           (launch, returning, blackout, orbit)),
)

performance = Performance(
    tempo=(120, 130), modes=("major", "mixolydian", "lydian"),
    voices=("prism_arp.mood", "octave_bass.mood"),
    pad=Pad("disco_strings.mood", level=.18),
    pulse_bass=True, gains=(.39, .29), octave_lift=False,
    drums=disco_drums(
        Hit("hat", (6, 22), .19), Hit("hat", (14, 30), .31, chance="step"),
        Hit("hat", (27, 29, 31), .28, every=4, ramp=.075),
    ),
    kit=LASER_KIT,
    effects=Effects(echo=1, dotted=.65, echo_mix=.33, feedback=(.39, .53),
                    chorus=.72, reverb=.66, reverb_mix=.22),
)
