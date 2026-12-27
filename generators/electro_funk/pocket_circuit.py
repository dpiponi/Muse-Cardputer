"""A clipped clavinet hook with a bass line that dances around the kick."""
from muse.arrangement import generator, euclidean
from muse.constraints import at, avoid, resolve_to
from muse.performance import Effects, Performance, Hit, Breakbeat
from muse.sections import Section, theme, fragment, reverse, transpose
from muse.song import Song, Theme

score = generator(
    name="Pocket Circuit", approach="motif", lead="x.x.xx.x", bass="x.xx.x.x",
    bass_variation=euclidean(5, 8, rotate=1), chord_every=1, shape=1,
    bass_part="root", center=8,
    harmony=(avoid("repeated chords"),),
    melody=(at(4, resolve_to("third")), at(8, resolve_to("root"))),
)

riff = Section("Pocket", bars=8)
answer = Section("Reply", bars=4, melody=reverse(fragment(theme, 4)), shift=1)
lift = Section("Lift", bars=4, melody=transpose(theme, 2), add="..x...x.")
breakdown = Section("Break", bars=2, keep="........", drums="kick")

song = Song(
    keys=("A", "C", "D", "E", "G"), chord_lengths=(1, 2, 1),
    theme=Theme(starts=(0, 2, 4), leap_at=4, leap=(2, 3), endings=(0, 4, 7)),
    rhythms=(score.lead, "x..x.xx.", euclidean(5, 8), "..x.xx.x"),
    pulses=("r..o.r..r.r..o.r", "r.r..o.r..r.r..o", "r..r..o.r..r.o.r"),
    forms=((riff, answer, riff, breakdown, lift),
           (answer, riff, lift, breakdown, riff, answer),
           (riff, breakdown, answer, lift, riff, lift)),
)

performance = Performance(
    tempo=(108, 118), modes=("mixolydian", "dorian", "major"),
    voices=("../../experiments/cardputer_adv/patches/electro_funk/lead.mood",
            "../../experiments/cardputer_adv/patches/electro_funk/bass.mood"),
    other_pairs=(("../../experiments/cardputer_adv/patches/electro_funk/lead_1.mood",
                  "../../experiments/cardputer_adv/patches/electro_funk/bass_1.mood"),
                 ("../../experiments/cardputer_adv/patches/electro_funk/lead_2.mood",
                  "../../experiments/cardputer_adv/patches/electro_funk/bass_2.mood")),
    borrow_leads=("../../experiments/cardputer_adv/patches/electro_funk/lead_1.mood",
                  "../../experiments/cardputer_adv/patches/electro_funk/lead_2.mood"),
    borrow_basses=("../../experiments/cardputer_adv/patches/electro_funk/bass_1.mood",
                   "../../experiments/cardputer_adv/patches/electro_funk/bass_2.mood"),
    pulse_bass=True, octave_lift=False,
    drums=Breakbeat(mix=.54, hits=(
        Hit("kick", (0, 6, 12, 20, 24), .82),
        Hit("kick", (29,), .43, chance="phrase"),
        Hit("snare", (8, 24), .76),
        Hit("snare", (14, 30), .30, chance="step"),
        Hit("hat", (0, 4), .09, cycle=8),
        Hit("hat", (2, 6), .055, cycle=8, chance="step"),
    )),
    effects=Effects(chorus=.28, echo=.12,
                    echo_mix=.12, reverb=.12),
)
