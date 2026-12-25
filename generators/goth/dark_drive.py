"""Dark drive: a goth arrangement."""
from muse.song import Song, Theme
from muse.sections import Section, theme, Melody, fragment, reverse, transpose, kick_only
from generators import rhythms
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, avoid, chord, maximum_leap, require, resolve_to

score = generator(
    name="Dark drive",
    approach="motif",
    # Eight eighth-note steps, left to right: x = play, . = rest.
    lead="xx.xx.xx",
    bass="xx.xx.xx",
    chord_every=1,  # bars per chord
    harmony=(
        avoid("repeated chords"),
        at(5, chord(2)),
        at(8, chord(4)),
    ),
    melody=(
        maximum_leap(7),
        require("no repeated notes"),
        at(4, resolve_to("third")),
        at(8, resolve_to("root")),
    ),
    shape=1,        # motif offset or arpeggio pattern (0–3)
    bass_part="driving",
    center=7,       # position in the chosen scale
)


# Cut the guitar out for two bars, then let it return without the drums.
verse = Section("Verse")
descent = Section("Descent", melody=Melody(descend=4), keep="xx.x.xxx")
bass_solo = Section("Bass solo", bars=2, keep="........")
guitar = Section("Exposed guitar", bars=2, drums="off", bass="off",
                 melody=reverse(theme), attacks=4)
march = Section("March", bars=4, drums=kick_only, melody=fragment(theme, 4))
chorus = Section("Chorus", melody=transpose(theme, 2), add="x...x...", distortion=1.2)

# Begin high and fall away over the written eight-bar progression.
song = Song(
    keys=('A', 'B', 'C', 'D', 'E', 'G'),
    chord_lengths=(1,),
    theme=Theme(starts=(4, 5, 7), endings=(0, 2), max_step=2,
                leap_at=3, leap=(3, 4)),
    rhythms=(score.lead, 'x.xx.x.x', 'xx.x..xx', 'x.x.xx.x'),
    forms=(
        (verse, descent, bass_solo, guitar, march, chorus),
        (march, verse, chorus, descent, march, bass_solo, guitar, chorus),
        (descent, march, bass_solo, guitar, verse, chorus, descent),
    ),
)

performance = Performance(
    tempo=(100, 124),
    modes=('harmonic_minor', 'minor', 'phrygian'),
    voices=('guitar_lead_0', 'goth_bass_0'),
    borrow_leads=('goth_lead_0', 'guitar_lead_2'),
    borrow_basses=('post_punk_bass_1', 'goth_bass_2'),
    drums=rhythms.goth,
    effects=Effects(chorus=1, echo=0.55, reverb=0.75),
)
