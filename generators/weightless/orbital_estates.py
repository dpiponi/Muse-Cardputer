"""Digital bells over deep bass, with a wide view and a slow backbeat."""
from generators.weightless import MINOR_PENTATONIC
from muse.arrangement import generator
from muse.performance import Breakbeat, Effects, Hit, Kit, Pad, Performance
from muse.sections import Section, fragment, reverse, theme, transpose
from muse.song import Song, Theme

score = generator(
    name="Orbital Estates", approach="motif", lead=".xx..x.x", bass="xxxxxxxx",
    chord_every=2, bass_part="root", center=10, shape=1, require_note={},
)
survey = Section("Survey", bars=8)
closeup = Section("Close approach", bars=6, shift=2, melody=reverse(theme))
cut = Section("Lights out", bars=2, keep="........", drums="off", bass="off")
open_up = Section("Wide shot", bars=8, melody=transpose(fragment(theme, 5), 2))

source = Song(
    keys=("C", "D", "E", "F", "G"), chord_lengths=(2, 2, 1),
    lead_pitch_classes=MINOR_PENTATONIC,
    theme=Theme(starts=(0, 1, 4), endings=(0, 2, 4), max_step=2, leap_at=3, leap=(5, 6, 7)),
    rhythms=(score.lead, "x...xx.x", "..xx.x.x", "x.xx..x."),
    pulses=("r.........r.....", "r......r....r...", "..r.....r......."),
    forms=((survey, closeup, cut, open_up), (closeup, survey, cut, open_up, survey),
           (open_up, closeup, cut, survey)),
)

performance = Performance(
    tempo=(139, 150), modes=("minor", "dorian", "minor"),
    voices=("../radiophonic/metal_key.mood", "sliding_sub.mood"),
    pad=Pad("ice_strings.mood", level=.076, voicing="seventh", bars="xx....xx"),
    pulse_bass=True, octave_lift=False, gains=(.45, .36), mix_level=.83,
    drums=Breakbeat(sweep=72, mix=.49, hits=(
        Hit("kick", (0,), .79), Hit("kick", (11, 24), .66, chance="step"),
        Hit("snare", (16,), .76, chance="early"), Hit("snare", (18,), .7, chance="late"),
        Hit("hat", (7, 23, 29), .085, chance="step"),
    )),
    kit=Kit(snare="../jungle/rim_click.mood"),
    effects=Effects(route="master", echo=1, dotted=.64, echo_mix=.26, feedback=(.33, .49),
                    damping=.51, reverb=1, reverb_mix=.68, reverb_decay=.90),
)
