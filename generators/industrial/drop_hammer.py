"""Half-time stomp with a low distorted riff and a double strike."""
from muse.song import Figures
from muse.performance import Metal, Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, prefer, resolve_to

kick  = "x.....x...x....x"
snare = "........x......."
# Two bars per phrase. X is the original full blow, x a lighter tap.
# Each phrase plays once before the player reshuffles the set.
steel_phrases = (
    ("...X.x..........", "............X..."),
    ("................", "......x......X.."),
    ("X...............", "................"),
    (".........x.x....", "...X............"),
    ("................", "..............xX"),
    ("......X.........", ".........x......"),
    ("...X.x......X.x.", "................"),
    ("..........x.....", "X.....x........X"),
    ("................", "................"),
    (".....x.......X..", "........x.x....."),
)

# The bass carries the groove. Let the guitar interrupt it, disappear,
# then build up to a single busy turnaround in the second eight bars.
strikes = (
    "x..xx...",
    "........",
    ".....x..",
    "...x..x.",
    "x.......",
    "........",
    "........",
    "......xx",

    "x..xx...",
    ".....x..",
    "..x..x..",
    "x..x....",
    "........",
    "...x....",
    "x..xx.xx",
    "x.......",
)


def entries(bar):
    return strikes[bar]


def contour(bar, step, riff):
    # Answer the opening stab from higher up, then descend into the break.
    return riff[step] + (0, 2, 0, -2)[bar // 4]


score = generator(
    name="Drop Hammer",
    approach="motif",
    lead="xxxxxxxx",
    bass="x..x..xx",
    chord_every=2,
    harmony=(prefer("repeated chords"),),
    melody=(at(4, resolve_to("fifth")), at(8, resolve_to("root"))),
    shape=1,
    bass_part="root",
    center=5,
)


# Pick two related riffs per seed. Rhythm masks can omit a strike.
figures = Figures(
    lines=(
        (0, 0, 2, 4, 3, 1, 0, -1),
        (-2, 0, 1, 3, 5, 4, 2, 0),
        (4, 2, 1, 0, 0, 3, 1, 0),
        (5, 3, 0, -2, -1, 2, 0, 1),
        (0, 1, 3, 1, 0, -2, 3, 4),
        (0, 0, -2, -1, 3, 2, 1, -2),
    ),
    keys=('A', 'C', 'D', 'E', 'F#'),
    rhythms=(score.lead, 'xxxx.xxx', 'xx.xxxxx', 'xxxxxx.x'),
    bass=(score.bass, 'x.x..xx.', 'xx.x..x.'),
    forms=('AABA', 'ABBA', 'AABAB'),
    bars_per_part=4,
)


performance = Performance(
    tempo=(112, 136),
    modes=('phrygian', 'minor', 'dorian'),
    voices=('guitar_lead_1', 'goth_bass_2'),
    borrow_basses=('post_punk_bass_1', 'darksynth_bass_0'),
    gains=(0.185, 0),  # About 3 dB below automatic guitar level.
    drums=Metal(frequency=544.264913, sweep=65, level=.16, decay=.9994),
    effects=Effects(phaser=0.35, reverb=0.25),
)
