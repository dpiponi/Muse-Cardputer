"""Dubwise jungle. Skanking organ, half-speed bass, and rim answers."""
from muse.arrangement import generator
from muse.performance import Breakbeat, Effects, Hit, Kit, Performance
from muse.sections import Section, fragment, reverse, theme
from muse.song import Song, WrittenTheme

score = generator(
    name="Sound System", approach="motif", lead=".x.x.x.x", bass="x...x...",
    chord_every=2, bass_part="root", center=8, shape=0,
)
call = Section("Skank", bars=4, melody=fragment(theme, 4))
answer = Section("Rim answer", bars=4, melody=reverse(theme), keep="...x...x")
version = Section("Bass version", bars=4, drums="kick", attacks=1)
push = Section("Full stack", bars=8, melody=fragment(theme, 6), add=".....x..")

source = Song(
    keys=("D", "E", "G", "A"), chord_lengths=(2, 2, 1),
    theme=WrittenTheme((0, 2, 4, 3, 1, 4, (1, 2), 0)),
    rhythms=(score.lead, ".x...x.x", "...x.x.x"),
    pulses=("r.....r...o..r..", "r..r......r...o.", "r.....o.r..r...."),
    forms=((call, answer, version, push), (call, version, push, answer, push)),
)

performance = Performance(
    tempo=(158, 172), modes=("minor", "dorian", "mixolydian"),
    voices=("../ambient/harbour_organ.mood", "dub_sub.mood"),
    octave_lift=False, pulse_bass=True, gains=(.31, .28),
    drums=Breakbeat(phrase_bars=1, sweep=102, mix=.61, hits=(
        Hit("kick", (0, 9, 16, 23), .83),
        Hit("snare", (8, 21), .81),
        Hit("snare", (13, 27), .36, chance="early"),
        Hit("snare", (6, 25, 30), .41, chance="late"),
        Hit("hat", (2, 6), .107, cycle=8),
        Hit("hat", (11, 17, 28), .076, chance="step"),
    )),
    kit=Kit(snare="rim_click.mood"),
    effects=Effects(route="lead", echo=1, dotted=.8, echo_mix=.47, damping=.57,
                    feedback=(.48, .68), reverb=.64, reverb_mix=.23),
)
