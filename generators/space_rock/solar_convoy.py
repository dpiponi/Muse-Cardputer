"""A driving live-band arrangement with low fuzz guitar and picked bass."""
from muse.arrangement import generator
from muse.constraints import at, prefer, resolve_to
from muse.performance import Breakbeat, Effects, Hit, Kit, Performance
from muse.sections import Section, fragment, reverse, theme
from muse.song import Song, Theme

score = generator(
    name="Solar Convoy", approach="motif", lead="xxx.xx.x", bass="xxxxxxxx",
    chord_every=2, bass_part="driving", center=6, shape=2,
    melody=(at(8, resolve_to("root")),), harmony=(prefer("repeated chords"),),
)

drive = Section("Drive", bars=8, picking="mx.xmxxx", melody=fragment(theme, 4))
flare = Section("Flare", bars=8, picking="xx.xxxxx", melody=reverse(theme), distortion=1.25)
drift = Section("Bass and cymbals", bars=4, keep="..x...x.", attacks=2)
charge = Section("Charge", bars=8, picking="mxxmxx.x", shift=1)

source = Song(
    keys=("D", "E", "F", "G", "A"), chord_lengths=(2,),
    theme=Theme(starts=(0, 2, 4), endings=(0, 2, 4), max_step=2, leap_at=4, leap=(3, 4)),
    rhythms=(score.lead, "xx.xxx.x", "x.x.xxxx", "xxxx.x.x"),
    forms=((drive, flare, drift, charge), (flare, drift, drive, charge),
           (charge, drive, drift, flare, drive)),
)

performance = Performance(
    tempo=(127, 145), modes=("minor", "dorian", "mixolydian"),
    voices=("../prog_rock/valve_guitar.mood", "post_punk_bass_1"),
    gains=(.36, .29), octave_lift=False,
    drums=Breakbeat(phrase_bars=2, sweep=86, mix=.63, hits=(
        Hit("kick", (0, 16, 24), .84),
        Hit("kick", (12, 28), .68, chance="phrase"),
        Hit("snare", (8, 24), .91),
        Hit("snare", (27, 29, 31), .31, every=4, ramp=.11),
        Hit("hat", (0, 4), .14, cycle=8),
        Hit("hat", (6,), .056, cycle=8, chance="late"),
    )),
    kit=Kit(snare="../big_beat/crack.mood"),
    effects=Effects(route="lead", phaser=.85, slow_sweep=True, echo=.82,
                    echo_mix=.24, feedback=(.34, .53), reverb=1, reverb_mix=.22),
)
