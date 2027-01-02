"""Electronic space rock with clipped sequences, octave bass and echo bends."""
from muse.arrangement import generator
from muse.performance import EchoBend, Effects, Groove, Performance
from muse.sections import Section, fragment, reverse, theme, transpose
from muse.song import Song, Theme

score = generator(
    name="Carrier Wave", approach="arpeggio", lead="xx.xxx.x", bass="xxxxxxxx",
    chord_every=1, bass_part="root", center=8, shape=3,
)

search = Section("Search", bars=8, melody=fragment(theme, 5))
lock = Section("Phase lock", bars=8, add="x..x.x..", melody=transpose(theme, 2))
gap = Section("Signal loss", bars=4, drums="off", bass="off", attacks=2)
burst = Section("Transmission", bars=8, melody=reverse(theme), bass="double")

source = Song(
    keys=("C", "D", "E", "G", "A"), chord_lengths=(1, 2, 2),
    theme=Theme(starts=(0, 2, 4), endings=(0, 2, 4), max_step=2, leap_at=5, leap=(3, 4)),
    rhythms=(score.lead, "xxx..xxx", "x.xx.xx.", "xx.x.xxx"),
    pulses=("r..r..o.r..r..o.", "r.r.o...r..r.o..", "r...o.rrr...o.r."),
    forms=((search, lock, gap, burst), (lock, gap, search, burst, lock),
           (burst, search, gap, lock)),
)

performance = Performance(
    tempo=(110, 126), modes=("minor", "dorian", "mixolydian"),
    voices=("../berlin_school/rotor.mood", "../jungle/dub_sub.mood"),
    pulse_bass=True, octave_lift=False, gains=(.38, .26),
    drums=Groove(kick="x.x.x.x.", snare="..x...x.", hats="oxoxoxox", mix=.52,
                 kick_level=.82, hat_level=.12, sweep=104),
    effects=Effects(route="lead", phaser=.7, slow_sweep=True, echo=1, dotted=.67,
                    echo_mix=.5, feedback=(.43, .59), damping=.33,
                    bend=EchoBend(amount=-.15, every=12)),
)
