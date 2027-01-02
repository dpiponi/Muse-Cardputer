"""A half-time bass riff and a wavering beacon over a long, dark backdrop."""
from muse.arrangement import generator
from muse.performance import Effects, Groove, Pad, Performance
from muse.sections import Section, fragment, invert, theme, transpose
from muse.song import Song, Theme

score = generator(
    name="Gravity Well", approach="melody", lead="x.xx.x.x", bass="x..xx.x.",
    chord_every=2, bass_part="chord tones", center=8, shape=0,
)

beacon = Section("Beacon", bars=4, melody=fragment(theme, 4), drums="kick")
heavy = Section("Heavy orbit", bars=8, melody=invert(theme), shift=2)
weightless = Section("Weightless", bars=4, drums="off", bass="off", attacks=2)
returning = Section("Re-entry", bars=8, melody=transpose(theme, 2), add=".....x..")

source = Song(
    keys=("C", "D", "E", "F", "G"), chord_lengths=(2, 2, 1),
    theme=Theme(starts=(0, 2, 4), endings=(0, 2, 4), max_step=2, leap_at=3, leap=(3, 4)),
    rhythms=(score.lead, "x..xx.xx", "xx.x..xx", "xx..x.xx"),
    forms=((beacon, heavy, weightless, returning), (heavy, beacon, weightless, returning),
           (returning, heavy, weightless, beacon, heavy)),
)

performance = Performance(
    tempo=(90, 105), modes=("phrygian", "minor", "dorian"),
    voices=("beacon.mood", "experimental_bass_2"),
    gains=(.37, .23), octave_lift=False,
    pad=Pad("../synthwave/afterglow.mood", level=.09, bars="xx..xxxx"),
    drums=Groove(kick="x.....x.x...x...", snare="....x.......x..o",
                 hats="..o...x.", mix=.49, sweep=75),
    effects=Effects(route="lead", echo=1, dotted=.8, echo_mix=.54,
                    feedback=(.48, .67), damping=.38, reverb=1, reverb_mix=.37),
)
