"""Night drive. Keep the wheels turning when the bright arpeggio falls away."""
from muse.performance import Effects, Performance, Pad, Groove, Kit
from muse.arrangement import generator, euclidean
from muse.constraints import at, avoid, resolve_to
from muse.song import Song, Theme
from muse.sections import Section, theme, transpose, reverse, fragment

score = generator(
    name="Neon sequence", approach="arpeggio", center=7, shape=0,
    lead="xxxxxxxx", bass="xxxxxxxx", chord_every=1, bass_part="root",
    harmony=(avoid("repeated chords"),), melody=(at(8, resolve_to("root")),),
)

road = Section("Headlights", bars=8)
tunnel = Section("Tunnel", bars=4, drums="kick", melody=fragment(theme, 3), attacks=2)
rush = Section("Passing", bars=8, add="xxxxxxxx", melody=transpose(theme, 2))
signs = Section("Signs", bars=4, shift=1, melody=reverse(theme))
coast = Section("Coast", bars=2, keep="........", drums="kick")

song = Song(
    keys=("A", "B", "C", "D", "E"), chord_lengths=(1, 1, 2),
    theme=Theme(starts=(0, 2, 4), endings=(0, 4, 7), leap_at=4, leap=(3, 4, 5)),
    rhythms=(score.lead, euclidean(5, 8), "xxx.x.xx", "x.xxx.xx"),
    pulses=("r..or.r.r..or.r.", "r.r.r..or.r.r..o", "r..rr.o.r..rr.o."),
    forms=((road, tunnel, rush, coast, signs), (signs, road, coast, tunnel, rush, road),
           (road, signs, rush, tunnel, signs, rush)),
)

performance = Performance(
    tempo=(113, 124), modes=("minor", "dorian", "major"),
    voices=("prism.mood", "berlin_school_bass_2"),
    borrow_basses=("synthwave_bass_0", "synthwave_bass_2", "../../examples/starter/fm_bass.mood"),
    pad=Pad("afterglow.mood", level=.061, bars="..xxxxxx"),
    pulse_bass=True, octave_lift=False,
    drums=Groove(kick="x.x.x.x.", snare="..x...x.", hats="oxoxoxox", duck=True, mix=.57),
    kit=Kit(snare="stadium.mood"),
    effects=Effects(chorus=.65, echo=1, dotted=.85, echo_mix=.34,
                    feedback=(.33, .5), damping=.48, reverb=.6),
)
