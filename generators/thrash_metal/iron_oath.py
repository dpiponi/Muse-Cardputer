"""Metallica influence. Low gallops and open fifths give way to a half-time riff."""
from muse.arrangement import generator
from muse.constraints import at, resolve_to, prefer
from muse.performance import Performance, Effects
from muse.sections import Section, theme, fragment, transpose, reverse, invert
from muse.song import Song, Theme


score = generator(
    name="Iron Oath", approach="motif", lead="xxxxxxxx", bass="x.xx.xx.",
    bass_part="driving", chord_every=2, center=5, shape=0,
    harmony=(prefer("descending fifths"),),
    melody=(at(4, resolve_to("fifth")), at(8, resolve_to("root"))),
)

gallop = Section("Gallop", picking="mgx.mgsx", melody=fragment(theme, 4))
riff = Section("Downstrokes", picking="mmxmmxx.", shift=1)
stomp = Section("Stomp", bars=4, picking="m.x.m.x.", drums="kick")
anthem = Section("Open fifths", picking="x.xx.x.x", melody=transpose(theme, 2))
stop = Section("Cut", bars=2, picking="g.x...m.", drums="off", bass="off")

song = Song(
    keys=("E", "F", "F#", "G", "A"), chord_lengths=(2, 1, 2),
    theme=Theme(starts=(0, 1, 4), leap_at=4, leap=(3, 4), endings=(0, 1, 4)),
    rhythms=(score.lead, "xxxx.xxx", "x.xxx.xx", "xxxxx.xx"),
    forms=((gallop, riff, stomp, anthem, stop),
           (riff, stomp, gallop, stop, anthem, riff),
           (gallop, anthem, riff, stop, stomp, gallop)),
)
performance = Performance(
    tempo=(142, 168), modes=("minor", "phrygian", "harmonic_minor"),
    voices=("thrash_metal_lead_0", "goth_bass_2"),
    borrow_basses=('post_punk_bass_1', 'goth_bass_0'),
    drums="pattern", kick="x.xx....x.xx..x.", snare="....x.......x...",
    hats="x.x.x.x.x.x.x.x.", snare_fill=".............xxx", sweep=90,
    effects=Effects(reverb=.45, reverb_mix=.15),
)
