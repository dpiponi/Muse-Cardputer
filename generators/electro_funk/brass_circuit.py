"""Short brass-like synth answers over a buoyant, syncopated pocket."""
from muse.arrangement import generator
from muse.constraints import at, prefer, resolve_to
from muse.performance import Effects, Performance, Hit, Breakbeat
from muse.sections import Section, theme, fragment, transpose
from muse.song import Song, Theme

score = generator(
    name="Brass Circuit", approach="melody", lead="x..x..x.", bass="xx..x.xx",
    bass_variation="x.xx..xx", chord_every=1, shape=0, bass_part="root", center=7,
    harmony=(prefer("repeated chords"),),
    melody=(at(4, resolve_to("third")), at(8, resolve_to("root"))),
)

stabs = Section("Stabs", bars=4, attacks=3)
call = Section("Call", bars=4, melody=fragment(theme, 4), shift=1)
reply = Section("Reply", bars=4, melody=transpose(theme, 2), add="...x...x")
drop = Section("Drop", bars=2, bass="off", drums="off", attacks=2)

song = Song(
    keys=("A", "C", "D", "E", "F", "G"), chord_lengths=(1, 1, 2),
    theme=Theme(starts=(0, 2, 4), leap_at=3, leap=(3, 4), endings=(0, 2, 4)),
    rhythms=(score.lead, "x...x.xx", ".x.xx.x.", "x.x...xx"),
    pulses=("r.r..o.r..r.r..o", "r..r.o.r.r..o.r.", "r.r.o.r..r..o.r."),
    forms=((stabs, call, reply, drop, stabs, reply),
           (call, stabs, drop, reply, call, reply),
           (stabs, drop, call, reply, stabs, call, reply)),
)

performance = Performance(
    tempo=(112, 124), modes=("mixolydian", "major", "dorian"),
    voices=("../../experiments/cardputer_adv/patches/electro_funk/lead_1.mood",
            "../../experiments/cardputer_adv/patches/electro_funk/bass_1.mood"),
    other_pairs=(("../../experiments/cardputer_adv/patches/electro_funk/lead.mood",
                  "../../experiments/cardputer_adv/patches/electro_funk/bass.mood"),
                 ("../../experiments/cardputer_adv/patches/electro_funk/lead_2.mood",
                  "../../experiments/cardputer_adv/patches/electro_funk/bass_2.mood")),
    borrow_leads=("../../experiments/cardputer_adv/patches/electro_funk/lead.mood",
                  "../../experiments/cardputer_adv/patches/electro_funk/lead_2.mood"),
    borrow_basses=("../../experiments/cardputer_adv/patches/electro_funk/bass.mood",
                   "../../experiments/cardputer_adv/patches/electro_funk/bass_2.mood"),
    pulse_bass=True, octave_lift=False,
    drums=Breakbeat(mix=.48, hits=(
        Hit("kick", (0, 10, 16, 22), .78),
        Hit("snare", (8, 24), .68),
        Hit("snare", (30,), .28, chance="phrase"),
        Hit("hat", (0, 2, 4, 6), .065, cycle=8),
        Hit("hat", (7,), .045, chance="step"),
    )),
    effects=Effects(chorus=.5, reverb=.16),
)
