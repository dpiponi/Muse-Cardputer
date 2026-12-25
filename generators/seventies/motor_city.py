"""Moroder influence. A recurring hook over a relentless octave pulse."""
from muse.arrangement import generator, euclidean
from muse.constraints import at, avoid, resolve_to
from generators import rhythms
from muse.performance import Effects, Performance
from muse.song import Song, Theme
from muse.sections import Section, theme, fragment, reverse, transpose, kick_only, roots_only, double_time

score = generator(
    name="Motor City",
    approach="motif",
    lead="..xx.x.x",
    bass="xxxxxxxx",
    chord_every=1,
    harmony=(avoid("repeated chords"),),
    melody=(at(4, resolve_to("third")), at(8, resolve_to("root"))),
    shape=0,
    bass_part="root",
    center=9,
)

# Let the sequencer keep its identity while the lead trades two-bar phrases.
cruise = Section("Cruise", bars=8)
pickup = Section("Pickup", bars=4, shift=1, drums=kick_only)
call = Section("Call", bars=2, melody=fragment(theme, 3), attacks=3)
reply = Section("Reply", bars=2, melody=transpose(reverse(theme), 2), shift=2)
coast = Section("Coast", bars=4, bass=roots_only, attacks=2, drums="off")
lift = Section("Lift", bars=8, melody=transpose(theme, 2), add="..x...x.")
sprint = Section("Sprint", bars=4, bass=double_time, melody=fragment(theme, 5))

song = Song(
    keys=("A", "C", "D", "E", "F#", "G"),
    chord_lengths=(1, 1, 2),
    # Start on the tonic triad, leap on note three, land on root or fifth.
    theme=Theme(starts=(0, 2, 4), leap_at=3, leap=(3, 4), endings=(0, 4, 7)),
    rhythms=(score.lead, "x..x.x.x", ".xx...x.", "x.x..xx.", euclidean(5, 8)),
    # Sixteenths. r = root, o = upper octave, . = rest.
    pulses=(
        "rorororororororo",
        "r.orr.orr.orroro",
        "ror.roorrorr.o.o",
        "rroo.rorrroo.ror",
        "roro.r.ororo.rro",
    ),
    forms=(
        (cruise, call, reply, call, reply, coast, sprint, lift),
        (pickup, cruise, lift, coast, call, reply, sprint, cruise),
        (cruise, sprint, call, reply, lift, sprint),
        (pickup, call, reply, cruise, coast, pickup, lift, cruise, sprint),
    ),
)

performance = Performance(
    tempo=(118, 132),
    modes=("minor", "dorian", "major"),
    voices=("synthwave_lead_2", "berlin_school_bass_2"),
    # Pick a whole pair so the lead and bass complement one another.
    other_pairs=(
        ("synthwave_lead_0", "berlin_school_bass_1"),
        ("berlin_school_lead_1", "synthwave_bass_2"),
    ),
    mix_level=0.84,
    octave_lift=False,
    pulse_bass=True,
    drums=rhythms.disco,
    effects=Effects(phaser=0.35, echo=0.25),
)
