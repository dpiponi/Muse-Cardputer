"""Gary Numan influence. A low, clipped cell over a persistent octave pulse."""
from muse.song import Song, Theme
from muse.performance import Groove, Effects, Performance
from muse.arrangement import generator
from muse.constraints import at, resolve_to

score = generator(
    name="Static relay",
    approach="motif",
    lead="x..xx...",
    bass="xxxxxxxx",
    chord_every=2,
    melody=(
        at(8, resolve_to("root")),
    ),
    shape=3,
    bass_part="root",
    center=5,
)


# Short, low repeated figures over the straight machine pulse.
song = Song(
    keys=('A', 'C', 'D', 'F#', 'G'),
    chord_lengths=(2, 1, 2),
    theme=Theme(starts=(0, 2), endings=(0, 2, 4), max_step=2,
                leap_at=3, leap=(3, 4)),
    rhythms=(score.lead, 'x.x...x.', '.x.x..xx', 'xx..x..x'),
    forms=('AFABA', 'AABFA', 'AFALB'),
)

performance = Performance(
    tempo=(108, 132),
    modes=('minor', 'dorian', 'major'),
    voices=('darkwave_lead_1', 'darkwave_bass_2'),
    borrow_leads=('post_punk_lead_2', 'goth_lead_2'),
    borrow_basses=('synthwave_bass_2', 'post_punk_bass_2', "../../examples/starter/fm_bass.mood"),
    drums=Groove(
        kick="x...x...", snare="....x...", hats=".x.x.x.x",
        kick_patch="../kits/relay_kick.mood",
        snare_patch="../kits/relay_snare.mood",
        hat_patch="../kits/relay_hat.mood",
    ),
    # Let the repeats move through the chorus before the room.
    effects=Effects(route="lead", order=("echo", "chorus", "reverb"),
                    chorus=.8, echo=.65, feedback=(.3, .52), reverb=.7),
)
