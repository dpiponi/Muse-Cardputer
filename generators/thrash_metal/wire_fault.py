"""Megadeth influence. Angular riffs and a moving wah over a displaced beat."""
from muse.arrangement import generator
from muse.constraints import at, resolve_to, prefer
from muse.performance import Performance, Effects
from muse.sections import Section, theme, fragment, transpose, reverse, invert
from muse.song import Song, Theme


score = generator(
    name="Wire Fault", approach="motif", lead="xx.xxxxx", bass="x..xx.x.",
    bass_part="chord tones", chord_every=1, center=6, shape=2,
    melody=(at(4, resolve_to("third")), at(8, resolve_to("root"))),
)
coil = Section("Coil", bars=5, picking="sx.mxs.x", melody=fragment(theme, 5))
reply = Section("Reply", bars=3, picking="x.gxx.tx", melody=invert(theme))
lock = Section("Lock", bars=8, picking="mxx.s6.x", shift=1)
solo = Section("Lead break", bars=6, picking="xtxt.sxt", melody=transpose(theme, 4))
cut = Section("Dry stop", bars=2, picking="x..s.x..", drums="off")

song = Song(
    keys=("E", "F#", "G", "A", "B"), chord_lengths=(1, 2),
    theme=Theme(starts=(0, 2, 5), leap_at=3, leap=(3, 5), endings=(0, 2, 4)),
    rhythms=(score.lead, "xxx.xxxx", "xxxxxxxx", ".xxx.xxx"),
    forms=((coil, reply, lock, solo, cut),
           (lock, coil, reply, coil, cut, solo),
           (coil, lock, cut, solo, reply, lock)),
)
performance = Performance(
    tempo=(151, 181), modes=("harmonic_minor", "minor", "dorian"),
    voices=("thrash_metal_lead_2", "baroque_bass_1"),
    borrow_basses=('post_punk_bass_1', 'goth_bass_2'),
    drums="pattern", kick="x..x..x.x..x.x..", snare="....x.......x...",
    hats="x.x..xx.x.x..xx.", snare_fill=".........x....xx", sweep=104,
    effects=Effects(echo=.55, echo_mix=.16, reverb=.4),
)
