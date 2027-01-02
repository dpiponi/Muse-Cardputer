"""A slower, lush disco arrangement with chiming arps and seventh chords."""
from generators.space_disco import LASER_KIT, disco_drums
from muse.arrangement import generator
from muse.performance import Effects, Hit, Pad, Performance, Swell
from muse.sections import Section, fragment, reverse, theme, transpose
from muse.song import Song, Theme

score = generator(
    name="Zero-G Ballroom", approach="arpeggio", lead="x.xx.xx.", bass="xxxxxxxx",
    chord_every=2, bass_part="root", center=11, shape=1,
)
doors = Section("Doors open", bars=4, melody=fragment(theme, 4), drums="kick")
dance = Section("Ballroom", bars=8)
float_away = Section("Float", bars=4, melody=reverse(theme), drums="off", bass="off", attacks=2)
lift = Section("Lift", bars=8, melody=transpose(theme, 2), add=".x..x..x")

source = Song(
    keys=("C", "D", "F", "G", "A"),
    chord_lengths=(2, 2, 1),
    theme=Theme(starts=(0, 2, 4), endings=(0, 2, 4), max_step=2, leap_at=5, leap=(3, 4)),
    rhythms=(score.lead, "xx.x.xx.", "x.x.xxxx", "xxx..xxx"),
    pulses=("r...o.r.r...o.r.", "r..ro...r..ro.r.", "r.o..or.r.o...or"),
    forms=((doors, dance, float_away, lift), (dance, doors, float_away, lift, dance),
           (lift, dance, float_away, doors, lift)),
)

performance = Performance(
    tempo=(112, 123), modes=("lydian", "major", "dorian"),
    voices=("../radiophonic/metal_key.mood", "octave_bass.mood"),
    pad=Pad("disco_strings.mood", level=.22, voicing="seventh"),
    pulse_bass=True, gains=(.43, .26), octave_lift=False, dynamics=Swell(10, 6, .75),
    drums=disco_drums(
        Hit("hat", (14, 30), .24), Hit("hat", (6, 22), .29, chance="phrase"),
        Hit("hat", (27, 31), .37, every=4), mix=.52,
    ),
    kit=LASER_KIT,
    effects=Effects(echo=1, dotted=1, echo_mix=.36, feedback=(.37, .55),
                    chorus=1, reverb=1, reverb_mix=.35),
)
