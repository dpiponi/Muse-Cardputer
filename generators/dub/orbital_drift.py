"""Space dub. Widely separated chimes drift across the beat on a slow tape loop."""
from muse.arrangement import generator
from muse.constraints import at, prefer, resolve_to
from muse.performance import Performance, Effects, Groove, Kit
from muse.sections import Section, theme, reverse, transpose, fragment
from muse.song import Song, Theme

score = generator(
    name="Orbital Drift", approach="melody", center=8, shape=0,
    lead="x.....x.", bass="x....x..", bass_part="root", chord_every=2,
    harmony=(prefer("repeated chords"),), melody=(at(8, resolve_to("root")),),
)

signal = Section("Signal", bars=6, attacks=2, melody=fragment(theme, 5))
float_out = Section("Weightless", bars=4, bass="off", drums="off", melody=reverse(theme))
orbit = Section("Orbit", bars=8, melody=transpose(theme, 2))
shadow = Section("Shadow", bars=3, keep="........", drums="kick")
returning = Section("Return", bars=4, shift=1, melody=reverse(theme))

song = Song(
    keys=("A", "C", "D", "F", "G"), chord_lengths=(2,),
    theme=Theme(starts=(0, 2, 4), leap_at=5, leap=(2, 3, 4), endings=(0, 2, 4)),
    rhythms=(score.lead, ".x.x....", "x....x..", "x...x..x", "..x...x."),
    forms=((signal, shadow, orbit, float_out, returning),
           (orbit, shadow, signal, float_out, orbit), (signal, returning, orbit, shadow, float_out, returning)),
)

performance = Performance(
    tempo=(60, 74), modes=("dorian", "lydian", "minor"),
    voices=("progressive_techno_lead_0", "../ambient/deep_water.mood"),
    borrow_leads=("experimental_lead_0", "ambient_lead_2"), borrow_basses=("belly.mood",),
    octave_lift=False, hold="pitch",
    drums=Groove(kick="x.......", snare="....x.......x..o", hats="..o...o.",
                 kick_level=.44, snare_level=.52, ghost_level=.21, soft_hat=.046, mix=.57),
    kit=Kit(snare="../psychedelic_fusion/clay.mood"),
    effects=Effects(chorus=.76, echo=1, loop_seconds=(5.5, 13.5), echo_mix=.89,
                    feedback=(.73, .89), damping=.19, reverb=1, reverb_mix=.61),
)
