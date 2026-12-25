"""A slow closing theme. Let the brass sing over close seventh chords."""
from muse.performance import Effects, Performance, Pad, Groove, Kit
from muse.arrangement import generator
from muse.constraints import at, avoid, maximum_leap, prefer, resolve_to
from muse.song import Song, Theme
from muse.sections import Section, theme, transpose, reverse, fragment

score = generator(
    name="Night melody", approach="melody", center=7, shape=0,
    lead="x..x..x.", bass="x....x..", bass_part="root", chord_every=2,
    harmony=(prefer("descending fifths"),),
    melody=(maximum_leap(5), prefer("stepwise motion"), avoid("repeated notes"),
            at(4, resolve_to("third")), at(8, resolve_to("root"))),
)

window = Section("Window", bars=4, drums="off", bass="off", melody=fragment(theme, 5))
verse = Section("Verse", bars=8)
reply = Section("Reply", bars=4, shift=1, melody=reverse(theme), drums="kick")
sky = Section("Skyline", bars=8, melody=transpose(theme, 3), add="....x...")
fade = Section("Credits", bars=4, attacks=1, drums="off")

song = Song(
    keys=("A", "C", "D", "F", "G"), chord_lengths=(2, 2, 1),
    theme=Theme(starts=(0, 2, 4), endings=(0, 2, 4), leap_at=3, leap=(3, 4)),
    rhythms=(score.lead, "x...xx..", "x.x..x.x", ".x..x.xx"),
    forms=((window, verse, reply, sky, fade), (verse, window, sky, reply, verse, fade),
           (window, reply, verse, sky, verse, sky, fade)),
)

performance = Performance(
    tempo=(84, 98), modes=("minor", "dorian", "major"),
    voices=("late_brass.mood", "synthwave_bass_1"),
    borrow_leads=("../../examples/starter/fm_brass.mood",),
    borrow_basses=("ambient_bass_2", "synthwave_bass_0"),
    pad=Pad("afterglow.mood", level=.079, voicing="seventh", bars="xxxxxx.x"),
    octave_lift=False, hold="pitch",
    drums=Groove(kick="x....x..", snare="....x...", hats=".o.x.o.x", mix=.44),
    kit=Kit(snare="stadium.mood"),
    effects=Effects(chorus=1, echo=.55, echo_mix=.24, reverb=1, reverb_mix=.52),
)
