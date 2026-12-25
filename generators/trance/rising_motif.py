"""Rising motif: a trance arrangement."""
from muse.song import Song, Theme
from muse.sections import Section, theme, fragment, transpose, kick_only
from generators import rhythms
from muse.performance import Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, resolve_to

score = generator(
    name="Rising motif",
    approach="motif",
    # Eight eighth-note steps, left to right: x = play, . = rest.
    lead="xxxxxxxx",
    bass=".x.x.x.x",
    chord_every=2,  # bars per chord
    melody=(
        at(8, resolve_to("root")),
    ),
    shape=2,        # motif offset or arpeggio pattern (0–3)
    bass_part="root",
    center=9,       # position in the chosen scale
)


# Strip away the offbeat bass and kick before the short rising pickup.
pulse = Section("Pulse", bars=8, melody=fragment(theme, 5), shift=1)
flight = Section("Flight", bars=8)
air = Section("Suspension", bars=8, bass="off", drums="off", attacks=3)
returning = Section("Return", bars=6, build=True, drums=kick_only, bass="roots")
pause = Section("Intake", bars=2, drums="off", bass="off",
                melody=transpose(fragment(theme, 3), 2), attacks=2)
peak = Section("Peak", bars=8, add="xxxxxxxx", melody=transpose(theme, 3))

# Build to a high landing and rebuild from a sparse breakdown.
song = Song(
    keys=('A', 'B', 'C', 'D', 'E', 'F#'),
    chord_lengths=(2, 1, 2),
    theme=Theme(starts=(0, 2), endings=(4, 7), max_step=2,
                leap_at=5, leap=(3, 4)),
    rhythms=(score.lead, 'x.xxxxxx', 'xx.xxx.x', 'x.xx.xxx'),
    forms=(
        (pulse, flight, air, returning, pause, peak),
        (flight, returning, pause, peak, air, pulse, peak),
        (pulse, air, returning, pause, flight, peak, returning, pause, peak),
    ),
)

performance = Performance(
    tempo=(128, 144),
    modes=('minor', 'dorian', 'major'),
    voices='trance',
    borrow_leads=('progressive_techno_lead_1',),
    borrow_basses=('synthwave_bass_2',),
    octave_lift=False,
    drums=rhythms.trance,
    effects=Effects(chorus=0.8, echo=0.65, reverb=0.7, saturation=0.6, bass_drive=True),
)
