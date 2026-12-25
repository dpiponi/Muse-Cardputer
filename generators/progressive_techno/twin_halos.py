"""Orbital influence. Let the chime slip in and out of phase with its echo."""
from muse.arrangement import generator, euclidean
from muse.constraints import at, avoid, resolve_to
from muse.performance import Effects, Performance
from muse.sections import Section, fragment, theme, transpose, reverse
from muse.song import Song, Theme

score = generator(
    name="Twin Halos", approach="motif", lead="x..x.x.x", bass="xxxxxxxx",
    chord_every=1, bass_part="root", center=8, shape=0,
    harmony=(avoid("repeated chords"),),
    melody=(at(4, resolve_to("third")), at(8, resolve_to("root"))),
)

# Five notes over four attacks per bar. The delayed notes fill in the gaps.
bells = Section("Chimes", bars=4, melody=fragment(theme, 5), drums="kick")
orbit = Section("Orbit", bars=8)
cross = Section("Crossing", bars=6, shift=1, melody=reverse(fragment(theme, 7)))
sky = Section("Clear sky", bars=4, bass="off", drums="off", attacks=3)
open_up = Section("Daylight", bars=8, melody=transpose(theme, 2), add="..x...x.")

song = Song(
    keys=("A", "C", "D", "E", "G"), chord_lengths=(1, 2, 2),
    theme=Theme(starts=(0, 2, 4), leap_at=4, leap=(3, 4), endings=(0, 4, 7)),
    rhythms=(score.lead, ".xx.x..x", euclidean(5, 8), "x.xx..x."),
    pulses=("r..o..r.r..o.r..", "..r.r..o..r.o.r.", "r..r..o...r..o.r"),
    forms=((bells, orbit, cross, sky, open_up),
           (orbit, bells, sky, cross, orbit, open_up),
           (bells, cross, orbit, open_up, sky, bells)),
)

performance = Performance(
    tempo=(120, 131), modes=("major", "lydian", "dorian"),
    voices=("progressive_techno_lead_0", "berlin_school_bass_1"),
    borrow_leads=('trance_lead_2', 'experimental_lead_1'),
    borrow_basses=('trance_bass_1', 'synthwave_bass_2'),
    pulse_bass=True, octave_lift=False,
    drums="pattern", kick="x...x...x...x...", snare="....x.......x...",
    hats="..x...x...x..xx.", kick_fill=".......x.......x",
    effects=Effects(echo=1, dotted=1, echo_mix=.34, chorus=.55, reverb=.6),
)
