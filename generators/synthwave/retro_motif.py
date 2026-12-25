"""Retro motif: a synthwave arrangement."""
from muse.song import Song, Theme
from muse.sections import Section, theme, fragment, invert, transpose
from muse.performance import Effects, Performance, Pad, Groove, Kit
from muse.arrangement import generator
from muse.constraints import at, resolve_to

score = generator(
    name="Retro motif",
    approach="motif",
    # Eight eighth-note steps, left to right: x = play, . = rest.
    lead="x.x.xx.x",
    bass="xx.xx.xx",
    chord_every=2,  # bars per chord
    melody=(
        at(8, resolve_to("root")),
    ),
    shape=0,        # motif offset or arpeggio pattern (0–3)
    bass_part="chord tones",
    center=8,       # position in the chosen scale
)


# Let the piano state a question high up and answer below the hook.
drive = Section("Drive", bars=8)
question = Section("Question", bars=4, melody=transpose(theme, 2), shift=1)
answer = Section("Answer", bars=4, melody=invert(theme), bass="roots")
horizon = Section("Horizon", bars=4, bass="off", melody=fragment(theme, 4), attacks=3)
reprise = Section("Reprise", bars=8, melody=transpose(theme, 3), add="x...x...")

# Leave room for the piano to answer, then open up the top register.
song = Song(
    keys=('A', 'C', 'D', 'E', 'G'),
    chord_lengths=(2, 1, 2),
    theme=Theme(starts=(0, 2, 4), endings=(0, 4, 7), max_step=2,
                leap_at=4, leap=(3, 4)),
    rhythms=(score.lead, 'x...xx.x', '.x.x.x.x', 'x.xx..x.'),
    forms=(
        (drive, question, answer, horizon, reprise),
        (question, answer, drive, question, horizon, answer, reprise),
        (drive, horizon, question, answer, question, answer, reprise, drive),
    ),
)

performance = Performance(
    tempo=(100, 112),
    modes=('minor', 'dorian', 'major'),
    voices=("tape_piano.mood", "synthwave_bass_0"),
    borrow_leads=("../../examples/starter/fm_piano.mood",),
    borrow_basses=("post_punk_bass_1", "berlin_school_bass_1"),
    pad=Pad("afterglow.mood", level=.075, voicing="seventh", bars="xxxx..xx"),
    hold="pitch", octave_lift=False,
    drums=Groove(kick="x..x.x..x....x.x", snare="..x...x...x..ox.",
                 hats="oxoxoxox", soft_hat=.032, mix=.52),
    kit=Kit(snare="stadium.mood"),
    effects=Effects(chorus=1, echo=1, throws="....xx.x" "..x....x",
                    echo_mix=.47, feedback=(.38, .57), damping=.63, reverb=.86),
)
