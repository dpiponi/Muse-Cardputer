"""Shpongle influence. A wandering flute, answering phrases and a lilting hand drum."""
from muse.arrangement import generator
from muse.constraints import at, prefer, resolve_to
from muse.performance import Performance, Effects, FramePattern, Kit
from muse.song import Figures

score = generator(
    name="Moon Pool", approach="motif", lead="x..xx.x.", bass="x...x...",
    center=8, shape=1, chord_every=2, bass_part="root",
    harmony=(prefer("repeated chords"),),
    melody=(at(4, resolve_to("third")), at(8, resolve_to("root"))),
)

def contour(bar, step, line):
    # Rise through three registers, then fold the call back on itself.
    if bar % 4 == 3:
        return line[7 - step] - 2
    return line[step] + (0, 2, 3)[bar % 4]

def entries(bar):
    if bar % 8 == 6:
        return "........"
    return "x...x..." if bar % 4 == 3 else "xxxxxxxx"

figures = Figures(
    lines=((0, 1, 3, 2, 1, 0, -1, 0), (4, 2, 1, 0, 3, 4, 2, 1),
           (1, 0, -1, 3, 4, 3, 1, 0), (0, 4, 3, 1, 2, 0, 1, -1),
           (2, 3, 4, 2, 0, 1, 3, 4), (3, 2, 0, -2, 0, 2, 1, 0)),
    keys=("D", "A", "E", "C", "G"),
    rhythms=(score.lead, "xx..x.xx", "x.x..x.x", "x..x.xxx"),
    bass=(score.bass, "x....x..", "x..x..x.", "x......."),
    forms=("ABBA", "AABAB", "ABBABA"), bars_per_part=4,
)

performance = Performance(
    tempo=(86, 104), modes=("phrygian", "harmonic_minor", "dorian"),
    voices=("english_folk_lead_2", "experimental_bass_2"),
    borrow_leads=("space_rock_lead_1",), borrow_basses=("ambient_bass_1",),
    hold="pitch", octave_lift=False,
    drums=FramePattern(centre="x..x..x.x....x..", rim=".x..x..x..x.x..x",
                       lilt=1.14, mix=.61),
    kit=Kit(centre="clay.mood", rim="../ambient/rim.mood"),
    effects=Effects(order=("echo", "phaser", "reverb"), echo=1, reverb=1,
                    phaser=.74, slow_sweep=True, echo_mix=.43, feedback=(.42, .63)),
)
