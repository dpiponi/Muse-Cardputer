"""A persistent boogie bass under a spare, sequenced lead line."""
from muse.arrangement import generator, euclidean
from muse.constraints import at, avoid, resolve_to
from muse.performance import Effects, Performance, Hit, Breakbeat
from muse.sections import Section, theme, reverse, transpose, kick_only, roots_only
from muse.song import Song, Theme

score = generator(
    name="Clockwork Boogie", approach="motif", lead="..x.x..x", bass="x.x.x.x.",
    bass_variation=euclidean(3, 8, rotate=2), chord_every=2, shape=2,
    bass_part="root", center=9,
    harmony=(avoid("repeated chords"),),
    melody=(at(8, resolve_to("root")),),
)

boogie = Section("Boogie", bars=8)
turn = Section("Turnaround", bars=2, melody=reverse(theme), shift=1)
thin = Section("Thin air", bars=4, bass=roots_only, drums=kick_only, attacks=2)
open_up = Section("Open up", bars=4, melody=transpose(theme, 3), add="x.......")

song = Song(
    keys=("A", "C", "D", "E", "G"), chord_lengths=(2, 1, 2),
    theme=Theme(starts=(0, 2, 4), leap_at=4, leap=(2, 3, 4), endings=(0, 4)),
    rhythms=(score.lead, "x...x..x", "..xx..x.", "x.x..xx."),
    pulses=("r..r..o.r..r..o.", "r.r..o.r..r.r..o", "r..o.r..r.r..o.r"),
    forms=((boogie, turn, boogie, thin, open_up),
           (thin, boogie, open_up, turn, boogie, turn),
           (boogie, open_up, turn, thin, boogie, open_up)),
)

performance = Performance(
    tempo=(104, 116), modes=("dorian", "mixolydian", "minor"),
    voices=("../../experiments/cardputer_adv/patches/electro_funk/lead_2.mood",
            "../../experiments/cardputer_adv/patches/electro_funk/bass_2.mood"),
    other_pairs=(("../../experiments/cardputer_adv/patches/electro_funk/lead.mood",
                  "../../experiments/cardputer_adv/patches/electro_funk/bass.mood"),
                 ("../../experiments/cardputer_adv/patches/electro_funk/lead_1.mood",
                  "../../experiments/cardputer_adv/patches/electro_funk/bass_1.mood")),
    borrow_leads=("../../experiments/cardputer_adv/patches/electro_funk/lead.mood",
                  "../../experiments/cardputer_adv/patches/electro_funk/lead_1.mood"),
    borrow_basses=("../../experiments/cardputer_adv/patches/electro_funk/bass.mood",
                   "../../experiments/cardputer_adv/patches/electro_funk/bass_1.mood"),
    pulse_bass=True, octave_lift=False,
    drums=Breakbeat(mix=.52, hits=(
        Hit("kick", (0, 12, 18, 22), .84),
        Hit("kick", (30,), .34, chance="phrase"),
        Hit("snare", (8, 24), .72),
        Hit("hat", (0, 3, 4, 7), .075, cycle=8),
        Hit("hat", (2, 6), .048, cycle=8, chance="step"),
    )),
    effects=Effects(tremolo=.25, echo=.14,
                    echo_mix=.11, reverb=.1),
)
