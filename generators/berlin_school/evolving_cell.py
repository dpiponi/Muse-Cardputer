"""Independent five- and seven-attack accents meet a rotating theme."""
from muse.song import Song, Theme
from muse.sections import Section, theme, Melody, fragment, reverse
from muse.performance import EchoBend, Effects, Performance, Pad
from muse.arrangement import euclidean, generator
from muse.constraints import at, resolve_to

score = generator(
    name="Evolving cell",
    approach="motif",
    # Eight eighth-note steps, left to right: x = play, . = rest.
    lead="xxxxxxxx",
    bass=".x.x.x.x",
    bass_variation=euclidean(3),  # sometimes use an evenly spaced rhythm
    chord_every=2,  # bars per chord
    melody=(
        at(8, resolve_to("root")),
    ),
    shape=1,        # motif offset or arpeggio pattern (0–3)
    bass_part="chord tones",
    center=8,       # position in the chosen scale
)


# Interlock cycles of five and seven attacks over the unbroken bass clock.
clock = Section("Clock", bars=8)
drift = Section("Drift", bars=7, melody=Melody(rotate=1))
five = Section("Five", bars=5, melody=fragment(theme, 5), shift=1)
seven = Section("Seven", bars=7, melody=reverse(fragment(theme, 7)))
echoes = Section("Echo space", bars=3, attacks=2)
rejoin = Section("Rejoin", bars=8, build=True, melody=Melody(rotate=3))

# Rotate one step each bar against the independently seeded bass.
song = Song(
    keys=('A', 'C', 'D', 'E', 'F#'),
    chord_lengths=(2, 2, 2, 1),
    theme=Theme(starts=(0, 2, 4), endings=(0, 2, 4), max_step=2,
                leap_at=6, leap=(2, 3)),
    rhythms=(score.lead, 'xxx.xxx.', 'xx.x.xx.', 'x.xxxxxx'),
    forms=(
        (clock, five, seven, echoes, rejoin),
        (drift, clock, seven, five, drift, echoes, rejoin),
        (five, drift, five, clock, echoes, seven),
    ),
)

performance = Performance(
    tempo=(94, 108),
    modes=('minor', 'dorian', 'mixolydian'),
    voices=("amber.mood", "divider.mood"),
    pad=Pad("../synthwave/afterglow.mood", level=.052, bars="....xxxxxx..xxxx"),
    octave_lift=False,
    # Gradually flood the gaps with repeats, then clear them for the next turn.
    effects=Effects(phaser=.76, slow_sweep=True, echo=1, dotted=1, echo_mix=.51,
                    damping=.53, ride=(.27, .36, .43, .56, .68, .79, .58, .28),
                    bend=EchoBend(amount=-.16, every=8)),
)
