"""Underworld influence. A stubborn low ostinato slowly opens up."""
from muse.arrangement import generator
from muse.constraints import at, prefer, resolve_to
from muse.performance import Effects, Groove, Performance, Swell
from muse.sections import Section, Melody, theme, fragment, transpose
from muse.song import Song, Theme

score = generator(
    name="Night Train", approach="arpeggio", lead="xx.xx.xx", bass="xxxxxxxx",
    chord_every=2, shape=2, center=5, bass_part="root",
    harmony=(prefer("repeated chords"),),
    melody=(at(8, resolve_to("root")),),
)

rail = Section("Rails", bars=8, melody=fragment(theme, 3), build=True)
motor = Section("Motor", bars=12, melody=Melody(rotate=1))
tunnel = Section("Tunnel", bars=4, attacks=2, drums="kick", bass="roots")
rush = Section("Overtake", bars=8, add="xxxxxxxx",
               melody=transpose(theme, 3), distortion=1.55, bass="double")
brake = Section("Brake", bars=4, drums="off", shift=2, bass="off")

song = Song(
    keys=("A", "B", "C", "D", "F#"), chord_lengths=(2, 2, 1),
    theme=Theme(starts=(0, 1), max_step=1, leap_at=6, leap=(2, 4), endings=(0, 2, 4)),
    rhythms=(score.lead, ".xxx.xxx", "x.xxxx.x", "xxx.xx.x"),
    pulses=("r.rrr.orr.rrr.o.", "r.r.rr.or.r.rr.o", "rr.rr.r.rr.or.r."),
    forms=((rail, motor, tunnel, rush, brake),
           (motor, rail, brake, rail, rush),
           (rail, tunnel, rail, motor, rush, tunnel, rush)),
)

performance = Performance(
    tempo=(128, 140), modes=("minor", "phrygian", "dorian"),
    voices=("progressive_techno_lead_1", "trance_bass_1"),
    borrow_leads=('berlin_school_lead_2', 'trance_lead_1'),
    borrow_basses=('berlin_school_bass_2', 'trance_bass_0'),
    pulse_bass=True, octave_lift=False, dynamics=Swell(rise=12, fall=4, floor=.72),
    drums=Groove(kick="x.x.x.x.", snare="..x...x." "..x..ox.", hats="oxoxoxox",
                 duck=True, mix=.83, sweep=106),
    effects=Effects(phaser=.8, slow_sweep=True, echo=.45, echo_mix=.19),
)
