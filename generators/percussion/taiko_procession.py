"""Original taiko phrases in a form inspired by Bergstrom's Compose By Number."""
from muse.arrangement import generator
from muse.constraints import at, avoid, chord, resolve_to
from muse.performance import Breakbeat, DrumSection, Effects, Hit, Kit, Performance, Swell

score = generator(
    name="Taiko Procession", approach="melody",
    lead="x...x...", bass="x.......",
    harmony=(avoid("repeated chords"), at(5, chord(0))),
    melody=(at(4, resolve_to("fifth")), at(8, resolve_to("root"))),
    chord_every=4, shape=1, bass_part="root", center=5,
)

# The lanes are named for their jobs here. Kit maps them to the drum patches.
def centre(steps, level, **options):
    return Hit("kick", steps, level, **options)


def rim(steps, level, **options):
    return Hit("snare", steps, level, **options)


def small_drum(steps, level, **options):
    return Hit("hat", steps, level, **options)


opening = DrumSection("Opening", 1, (
    (centre((0,), .84), rim((22, 28), .36)),
    (centre((0, 18), .69), rim((26,), .47)),
))
call = DrumSection("Call", 2, (
    (centre((0, 10, 16), .84), centre((22, 26), .66, every=2)),
    (centre((0, 12, 20), .8), rim((26, 28), .45, every=2)),
))
reply = DrumSection("Reply", 2, (
    (rim((2, 6, 12, 22, 26), .58), centre((16,), .62, every=2)),
    (rim((4, 10, 16, 19, 26), .49), centre((28,), .74, every=2)),
))
together = DrumSection("Together", 2, (
    (centre((0, 8, 16, 24), .84), rim((4, 12, 20, 28), .54)),
    (centre((0, 6, 16, 22), .8), rim((10, 14, 26, 30), .54)),
))
closing = DrumSection("Closing", 1, (
    (rim((4, 6, 8, 10), .32, ramp=.05), centre((16,), .94)),
    (centre((0, 4, 8), .69), rim((12, 14), .48), centre((16,), .96)),
))

performance = Performance(
    tempo=(68, 104),
    modes=("minor",) * 3,
    voices=("taiko_rim.mood", "taiko_centre.mood"),
    gains=(.045, .065),
    dynamics=Swell(rise=6, fall=2, floor=.7),
    drums=Breakbeat(
        hits=(small_drum((0, 8, 16, 24), .42), small_drum((6, 14, 22, 30), .22)),
        form=(opening, call, reply, together, closing),
        mix=.9,
    ),
    kit=Kit(kick="taiko_centre.mood", snare="taiko_rim.mood", hat="shime_daiko.mood"),
    effects=Effects(route="master", reverb=1, reverb_mix=.43),
)
