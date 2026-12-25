"""Slayer influence. Tremolo picking, tritone jabs and abrupt stops."""
from muse.arrangement import generator
from muse.constraints import at, resolve_to, prefer
from muse.performance import Performance, Effects
from muse.sections import Section, theme, fragment, transpose, reverse, invert
from muse.song import Song, Theme


score = generator(
    name="Pit Ritual", approach="melody", lead="xxxxxxxx", bass="xxxxxxxx",
    bass_part="root", chord_every=1, center=5, shape=0,
    melody=(at(8, resolve_to("root")),),
)
blast = Section("Blitz", bars=6, picking="ttgttg6t", melody=fragment(theme, 5))
slash = Section("Slash", bars=2, picking="m6.m6.x.", drums="kick")
run = Section("Chase", bars=8, picking="ggtsgttx", melody=reverse(theme))
pit = Section("Pit", bars=4, picking="m..6m.x.", bass="off")
scream = Section("Scream", bars=4, picking="x.ttx.tt", melody=transpose(theme, 5))

song = Song(
    keys=("E", "F", "F#", "G", "A"), chord_lengths=(1, 1, 2),
    theme=Theme(starts=(0, 1, 3), leap_at=5, leap=(3, 5), endings=(0, 1, 5)),
    rhythms=(score.lead, "xxx.xxx.", "x.xxxxxx", "xxxx.xx."),
    forms=((blast, slash, run, pit, scream),
           (run, slash, blast, scream, pit, slash),
           (blast, pit, blast, slash, scream, run)),
)
performance = Performance(
    tempo=(176, 208), modes=("phrygian", "harmonic_minor", "minor"),
    voices=("thrash_metal_lead_1", "goth_bass_0"),
    borrow_basses=('goth_bass_2', 'post_punk_bass_1'),
    drums="pattern", kick="xxx.x.xxx.x.xxx.", snare="..x...x...x...x.",
    hats="x...x...x...x...", kick_fill="...x.x.....x...x", sweep=76,
    effects=Effects(phaser=.25),
)
