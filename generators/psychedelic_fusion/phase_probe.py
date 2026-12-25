"""Eat Static influence. Rapid bass pulses against a shifting, pitch-diving acid line."""
from muse.arrangement import generator, euclidean
from muse.constraints import at, avoid, resolve_to
from muse.performance import Performance, Effects, Groove
from muse.sections import Section, theme, fragment, invert
from muse.song import Song, Theme

score = generator(
    name="Phase Probe", approach="arpeggio", lead="x.x.xx.x", bass="xxxxxxxx",
    center=6, shape=2, chord_every=1, bass_part="root",
    harmony=(avoid("repeated chords"),), melody=(at(8, resolve_to("root")),),
)

scan = Section("Scan", bars=8)
blip = Section("Blip", bars=3, melody=fragment(theme, 3), attacks=2)
swerve = Section("Swerve", bars=6, melody=invert(theme), shift=3)
burn = Section("Burn", bars=8, add="xxxxxxxx", build=True)
lock = Section("Lock", bars=2, drums="kick", melody=fragment(theme, 2))

song = Song(
    keys=("A", "E", "F", "D", "G"), chord_lengths=(1, 2),
    theme=Theme(starts=(0, 1, 4), leap_at=3, leap=(3, 4), endings=(0, 4)),
    rhythms=(score.lead, euclidean(5, 8), "xxx..xxx", ".xx.x.xx"),
    pulses=(".rrr.rrr.ror.rrr", ".rr..ror.rrr.r.r", ".r.r.rrr.rr..ror"),
    forms=((scan, blip, swerve, burn, lock), (swerve, scan, lock, scan, burn),
           (scan, lock, burn, blip, swerve, burn)),
)

performance = Performance(
    tempo=(138, 148), modes=("phrygian", "minor", "harmonic_minor"),
    voices=("probe.mood", "trance_bass_1"),
    borrow_basses=("trance_bass_0", "berlin_school_bass_2"),
    pulse_bass=True, octave_lift=False,
    drums=Groove(kick="x.x.x.x.", snare="..x...x...x..ox.", hats="oxoxoxox",
                 duck=True, sweep=125, mix=.72),
    effects=Effects(echo=1, dotted=1, echo_mix=.26, chorus=.57, feedback=(.26, .46)),
)
