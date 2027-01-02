"""A bright pentatonic flute line that flashes between sharp-edged silences."""
from generators.weightless import MAJOR_PENTATONIC
from muse.arrangement import generator
from muse.performance import Breakbeat, Effects, Hit, Kit, Performance
from muse.sections import Section, fragment, invert, theme, transpose
from muse.song import Song, Theme

score = generator(
    name="Jade Architecture", approach="melody", lead="xx...x.x", bass="xxxxxxxx",
    chord_every=2, bass_part="root", center=11, shape=1, require_note={},
)
angles = Section("Angles", bars=6, melody=fragment(theme, 5))
stairs = Section("Stairwell", bars=6, melody=invert(theme), shift=2)
void = Section("Void", bars=2, keep="........", bass="off", drums="off")
terraces = Section("Terraces", bars=8, melody=transpose(theme, 2), attacks=4)

source = Song(
    keys=("C", "D", "E", "F", "G"), chord_lengths=(1, 2, 2),
    lead_pitch_classes=MAJOR_PENTATONIC,
    theme=Theme(starts=(0, 2, 4), endings=(0, 2, 4), max_step=2, leap_at=4, leap=(5, 6, 7)),
    rhythms=(score.lead, "x.xx...x", "..xx..xx", ".xx.x..x"),
    pulses=("r.......r....o..", "..r.....r.......", "r.....r.....r..."),
    forms=((angles, void, stairs, terraces), (stairs, angles, void, terraces, stairs),
           (terraces, void, angles, stairs)),
)

performance = Performance(
    tempo=(135, 145), modes=("major", "mixolydian", "lydian"),
    voices=("../radiophonic/reed.mood", "sliding_sub.mood"),
    pulse_bass=True, octave_lift=False, gains=(.5, .37), mix_level=.86,
    drums=Breakbeat(phrase_bars=1, sweep=85, mix=.42, hits=(
        Hit("kick", (0,), .74), Hit("kick", (21,), .73, chance="early"),
        Hit("snare", (12, 25), .61, chance="step"), Hit("snare", (18,), .57, chance="late"),
        Hit("hat", (5, 17, 28), .088, chance="step"),
    )),
    kit=Kit(snare="../jungle/rim_click.mood"),
    effects=Effects(echo=1, dotted=.8, echo_mix=.41, feedback=(.35, .54),
                    damping=.42, reverb=1, reverb_mix=.60, reverb_decay=.88),
)
