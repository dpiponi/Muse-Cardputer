"""A bright ticking miniature, with a struck-metal tune and little rim replies."""
from muse.arrangement import generator
from muse.performance import Breakbeat, Effects, Hit, Kit, Performance
from muse.sections import Section, fragment, invert, theme
from muse.song import Song, Theme

score = generator(
    name="Signal Box", approach="motif", lead="xx.x.x.x", bass="x.x..x..",
    chord_every=1, bass_part="chord tones", center=10, shape=1,
)
call = Section("Signal", bars=4, melody=fragment(theme, 5))
reply = Section("Reply", bars=4, melody=invert(theme), shift=2)
breakdown = Section("Just the clicks", bars=3, bass="off", attacks=2)
returning = Section("All relays", bars=6, add="x.x.....")

source = Song(
    keys=("C", "D", "E", "F", "G"), chord_lengths=(1, 1, 2),
    theme=Theme(starts=(0, 2, 4), endings=(0, 2, 4), max_step=2, leap_at=3, leap=(3, 4)),
    rhythms=(score.lead, "x.xx.xxx", "xx.xx.x.", "x..x.xxx"),
    forms=((call, reply, breakdown, returning), (reply, call, breakdown, returning, reply),
           (returning, call, breakdown, reply)),
)

performance = Performance(
    tempo=(108, 123), modes=("major", "lydian", "mixolydian"),
    voices=("metal_key.mood", "experimental_bass_0"),
    gains=(.56, .26), octave_lift=False,
    drums=Breakbeat(phrase_bars=2, mix=.45, sweep=76, hits=(
        Hit("kick", (0, 16), .58),
        Hit("snare", (5, 12, 21, 26), .67),
        Hit("snare", (28, 31), .38, chance="phrase"),
        Hit("hat", (0, 6), .092, cycle=8),
    )),
    kit=Kit(snare="../jungle/rim_click.mood"),
    effects=Effects(echo=1, dotted=.7, echo_mix=.36, feedback=(.35, .49), reverb=.73,
                    reverb_mix=.24, throws="x...x.x.x..x.x.."),
)
