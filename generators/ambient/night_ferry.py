"""Ambient dub. A dry plucked bass plays against a disappearing organ."""
from muse.arrangement import generator
from muse.constraints import at, maximum_leap, prefer, resolve_to
from muse.performance import Effects, Groove, Performance
from muse.sections import Section, fragment, reverse, theme
from muse.song import Song, Theme

score = generator(
    name="Night Ferry", approach="motif", lead=".x...x..", bass="xxxxxxxx",
    chord_every=2, bass_part="root", center=6, shape=0,
    melody=(maximum_leap(5), prefer("stepwise motion"), at(8, resolve_to("root"))),
    harmony=(prefer("repeated chords"),),
)

# Establish the bass alone. Bring the rim and offbeat organ in separately.
line = Section("Waterline", bars=2, keep="........", drums="off")
rim = Section("Rim", bars=2, keep="........")
skank = Section("Offbeat", bars=6, melody=fragment(theme, 4))
answer = Section("Answer", bars=4, melody=reverse(theme), add=".......x")
mist = Section("Mist", bars=2, drums="off", bass="off", attacks=1)
returning = Section("Wake", bars=4, drums="kick", shift=2, attacks=1)

song = Song(
    keys=("D", "E", "G", "A", "C"),
    chord_lengths=(2, 2, 1),
    theme=Theme(starts=(0, 2, 4), endings=(0, 4), max_step=2, leap_at=5, leap=(2, 3)),
    rhythms=(score.lead, "...x.x..", ".x.....x", "...x...."),
    # Sixteenths. Follow the root with a clipped octave or a late pickup.
    pulses=("r.....r...o..r..", "r..r......r...o.", "r.....o.r..r....",
            "r....r.r......o.", "r.......r..o.r.."),
    forms=((line, rim, skank, answer, mist, returning),
           (line, returning, skank, rim, answer, skank, mist),
           (line, skank, mist, answer, rim, returning, skank)),
)

performance = Performance(
    tempo=(60, 72), modes=("major", "mixolydian", "dorian"),
    voices=("harbour_organ.mood", "deep_water.mood"),
    borrow_leads=('progressive_techno_lead_2',),
    pulse_bass=True, octave_lift=False, hold="pitch",
    drums=Groove(kick="....x..." "....x..x", snare="....x..." "..o.x...",
                 hats=".o.x.o.x" ".o...x.o", kick_level=.38, snare_level=.36,
                 hat_level=.055, soft_hat=.023, mix=.54, snare_patch="rim.mood"),
    effects=Effects(route="lead", order=("phaser", "echo", "reverb"),
                    phaser=.45, slow_sweep=True, echo=1, echo_mix=.54,
                    feedback=(.49, .68), reverb=1, reverb_mix=.38),
)
