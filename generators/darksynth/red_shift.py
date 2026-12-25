"""Carpenter Brut influence. Fanfare punches over a racing octave bass."""
from muse.arrangement import generator
from muse.constraints import at, avoid, resolve_to
from muse.performance import Effects, Performance
from muse.song import Song, Theme
from muse.sections import (Section, theme, fragment, invert, reverse, transpose,
                           roots_only, octave_pulse, double_time, kick_only, full_kit)

score = generator(
    name="Red Shift", approach="motif",
    lead="x..xx.x.", bass="xxxxxxxx", chord_every=1,
    harmony=(avoid("repeated chords"),),
    melody=(at(4, resolve_to("fifth")), at(8, resolve_to("root"))),
    shape=1, bass_part="root", center=7,
)

# Each section reshapes the same seeded hook. Durations are in bars.
intro = Section("Ignition", bars=4, melody=fragment(theme, 3),
                attacks=2, bass=roots_only, drums=kick_only)
verse = Section("Chase", bars=8, melody=theme, bass=octave_pulse, drums=full_kit)
answer = Section("Mirror", bars=8, melody=invert(reverse(theme)), shift=1)
breakdown = Section("Coast", bars=4, melody=fragment(theme, 3),
                    keep="x.x.x.x.", bass=roots_only, drums="off")
build = Section("Restart", bars=4, build=True, drums=kick_only)
climax = Section("Overdrive", bars=8, melody=transpose(invert(theme), 4),
                 add="..x...x.", bass=double_time, distortion=1.4)

song = Song(
    theme=Theme(starts=(0, 1, 4), leap_at=3, leap=(4, 5), endings=(0, 4, 7)),
    keys=("A", "C", "D", "E", "F#"),
    chord_lengths=(1, 1, 2),
    rhythms=(score.lead, ".xx..x.x", "x.x..xx.", "xx.x..x."),
    # Leave holes before the upper octave snaps back in.
    pulses=("rr.orr.orr.or.ro", "r.orrr.or.orr.ro", "rro.rr.orro.r.oo", "r.ror.orr.rorr.o"),
    forms=(
        (intro, verse, answer, breakdown, build, climax),
        (intro, verse, breakdown, build, answer, climax),
        (intro, answer, verse, climax, breakdown, build, climax),
    ),
)

performance = Performance(
    tempo=(134, 152), modes=("harmonic_minor", "minor", "phrygian"),
    voices=("darksynth_lead_0", "darksynth_bass_0"),
    borrow_leads=('synthwave_lead_0', 'darksynth_lead_2'),
    borrow_basses=('goth_bass_2', 'darksynth_bass_2'),
    pulse_bass=True, octave_lift=False,
    drums="pattern", kick="x...x...x...x...", snare="....x.......x...",
    hats="..x...x...x...xx", snare_fill=".............x.x", sweep=108,
    effects=Effects(chorus=.6, reverb=.45, echo=.3, echo_mix=.18),
)
