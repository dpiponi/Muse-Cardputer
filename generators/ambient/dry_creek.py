"""Country ambient after SUSS and Bill Laswell. Steel swells over dub bass."""
from muse.arrangement import generator
from muse.constraints import at, avoid, maximum_leap, prefer, resolve_to
from muse.performance import Effects, Performance, Swell
from muse.sections import Section, fragment, reverse, theme, transpose
from muse.song import Song, Theme

score = generator(
    name="Dry Creek", approach="motif",
    lead="x....x..", bass="x.......",
    chord_every=2, bass_part="root", center=7, shape=0,
    melody=(maximum_leap(5), prefer("stepwise motion"), at(8, resolve_to("root"))),
    harmony=(avoid("repeated chords"),),
)

# The bass can answer alone, or leave the steel hanging in mid-air.
solo = Section("Open sky", bars=4, bass="off", melody=fragment(theme, 4))
road = Section("Two lanes", bars=8)
bend = Section("High bend", bars=4, melody=transpose(theme, 2), add="...x....")
reply = Section("Bass reply", bars=2, keep="........")
home = Section("Return", bars=6, melody=reverse(theme), shift=1)
last = Section("Afterglow", bars=2, bass="off", keep="x.......", melody=fragment(theme, 2))

song = Song(
    keys=("D", "G", "A", "E", "C"),
    chord_lengths=(2,),
    theme=Theme(starts=(0, 2, 4), endings=(0, 4), max_step=1,
                leap_at=4, leap=(2, 3, 4)),
    rhythms=(score.lead, "x..x....", "x.....x.", "x...x..x"),
    forms=((solo, road, reply, bend, home, last),
           (road, bend, solo, home, reply, road, last),
           (solo, home, road, bend, reply, home, last)),
)

performance = Performance(
    tempo=(60, 72), modes=("major", "mixolydian", "dorian"),
    voices=("small_hours.mood", "deep_water.mood"),
    hold="pitch", octave_lift=False, dynamics=Swell(5, 7, 0.67),
    effects=Effects(echo=1, reverb=1, dotted=0.45, tremolo=0.35, chorus=0.3),
)
