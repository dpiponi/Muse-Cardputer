"""An overdriven organ trio that trades a syncopated hook for a running solo."""
from muse.arrangement import generator
from muse.constraints import at, resolve_to
from muse.performance import Effects, Groove, Kit, Performance
from muse.sections import Section, fragment, theme, transpose
from muse.song import Song, Theme

score = generator(
    name="Rotary Engine", approach="arpeggio", lead="x.xxx.x.", bass="xxxxxxxx",
    chord_every=1, shape=2, bass_part="chord tones", center=8,
    melody=(at(8, resolve_to("root")),),
)
head = Section("Head", bars=8, melody=fragment(theme, 5))
solo = Section("Run", bars=8, add="xxxxxxxx", melody=transpose(theme, 2), distortion=1.45)
trades = Section("Bass break", bars=4, attacks=2, keep="....xxxx", drums="kick")
finish = Section("Closing tags", bars=4, keep="x..x..x.", distortion=1.6)

source = Song(
    keys=("C", "D", "E", "G"),
    chord_lengths=(1,),
    theme=Theme(starts=(0, 2, 4), endings=(0, 2, 4), max_step=2, leap_at=4, leap=(3, 4)),
    rhythms=(score.lead, "xx.x.xx.", "x.xx.xxx"),
    forms=((head, solo, trades, head, finish), (head, trades, solo, finish)),
)

performance = Performance(
    tempo=(112, 138), modes=("dorian", "mixolydian", "minor"),
    voices=("rotary_organ.mood", "goth_bass_2"),
    borrow_basses=("post_punk_bass_1",),
    drums=Groove(kick="x..x..x.", snare="..x...x...x...xo",
                 hats="xoxoxoxo", hat_level=.13, mix=.54),
    kit=Kit(kick="../kits/relay_kick.mood", snare="../kits/relay_snare.mood"),
    effects=Effects(route="lead", chorus=1, saturation=1, reverb=.75, reverb_mix=.19),
)
