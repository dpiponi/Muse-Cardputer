"""Eighties digital dub. A wonky keyboard hook over a syncopated drum machine."""
from muse.arrangement import generator
from muse.constraints import at, avoid, resolve_to
from muse.performance import Kit, Performance, Effects
from muse.song import Figures

score = generator(
    name="Digital Yard", approach="arpeggio", center=6, shape=1,
    lead="x..x.xx.", bass="x.xx..x.", bass_part="chord tones", chord_every=1,
    harmony=(avoid("repeated chords"),), melody=(at(8, resolve_to("root")),),
)

def contour(bar, step, line):
    return line[(step + 2 * (bar % 2)) % 8] + (0, 2, -1, 3)[bar // 4]

def entries(bar):
    if bar % 8 in (4, 5):
        return "........"
    return "x...x..." if bar % 4 == 3 else "xxxxxxxx"

figures = Figures(
    lines=((0, 4, 2, 0, 3, 1, 0, 1), (2, 0, 1, 4, 2, 0, -1, 0),
           (4, 2, 3, 1, 0, 4, 1, 2), (0, -1, 0, 3, 2, 4, 5, 0),
           (3, 2, 1, -1, 0, 1, 0, 3), (1, 3, 0, 2, 5, 3, 0, 4)),
    keys=("F", "C", "G", "D", "Bb"),
    rhythms=(score.lead, "xx...x.x", "x.x..x.x", "x..xx..x"),
    bass=(score.bass, "x..x.x.x", "x.x..xx.", "xx..x.x."),
    forms=("AABA", "ABBABA", "AAABAB"), bars_per_part=2,
)

performance = Performance(
    tempo=(84, 102), modes=("minor", "mixolydian", "dorian"),
    voices=("plastic.mood", "berlin_school_bass_1"),
    borrow_basses=("chiptune_bass_2", "experimental_bass_0"),
    octave_lift=False, hold="pitch",
    drums="pattern", swing=56, kick="x.....x...x..x..", snare="....x.......x...",
    hats="..x...x.x.x...xx", snare_fill="..............x.", hat_levels=(.076,.047),
    kit=Kit(kick="../kits/relay_kick.mood", snare="../kits/relay_snare.mood"),
    effects=Effects(echo=1, dotted=1, echo_mix=.64, damping=.42, phaser=.6,
                    throws="...x.xx." "x......x" "..x..x.." "x..xx..x",
                    ride=(.32, .51, .72, .96, .89, .36, .42, .59)),
)
