"""Boards of Canada influence. A worn, repeating phrase over slow bass changes."""
from muse.song import Song, Theme
from muse.sections import Section, theme, fragment, reverse, transpose
from muse.performance import Breakbeat, Hit, Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, resolve_to

score = generator(
    name="Sun print",
    approach="motif",
    lead="x..xx.x.",
    bass="x...x...",
    chord_every=2,
    melody=(
        at(8, resolve_to("root")),
    ),
    shape=0,
    bass_part="root",
    center=8,
)


# A worn loop loses a beat, sticks on a pair of notes and starts again.
loop = Section("Loop", bars=8)
slip = Section("Slip", bars=5, shift=1, melody=fragment(theme, 7))
stuck = Section("Stuck", bars=1, melody=fragment(theme, 2), add="xxxxxxxx")
bleach = Section("Bleach", bars=3, bass="off", drums="off", melody=transpose(theme, -3))
rewind = Section("Rewind", bars=4, melody=reverse(theme), drums="kick")

# Let the worn loop slip out of phase and settle back.
song = Song(
    keys=('A', 'C', 'Eb', 'F', 'G'),
    chord_lengths=(2, 2, 2, 1),
    theme=Theme(starts=(0, 2, 4), endings=(0, 2, 4), max_step=2,
                leap_at=6, leap=(2, 3)),
    rhythms=(score.lead, 'x..x..xx', '.xx.x...', 'x.x...x.'),
    forms=(
        (loop, slip, stuck, stuck, bleach, loop, rewind),
        (slip, loop, rewind, bleach, stuck, loop),
        (loop, rewind, slip, rewind, stuck, bleach),
    ),
)

performance = Performance(
    tempo=(96, 128),
    modes=('dorian', 'lydian', 'minor'),
    voices=('synthwave_lead_1', 'ambient_bass_2'),
    borrow_leads=('experimental_lead_2', 'hip_hop_lead_2', "../../examples/starter/fm_piano.mood"),
    borrow_basses=('hip_hop_bass_2', 'space_rock_bass_1'),
    drums=Breakbeat(wow=.0014, flutter=.00042, hits=(
        Hit("kick", (0, 14), .72),
        Hit("kick", (22,), .72, chance="phrase"),
        Hit("snare", (16,), .65),
        Hit("snare", (29,), .19, every=4),
        Hit("hat", (0,), .027, cycle=8),
        Hit("hat", (5,), .055, cycle=8),
    )),
    effects=Effects(chorus=0.8, echo=0.65, reverb=0.7),
)
