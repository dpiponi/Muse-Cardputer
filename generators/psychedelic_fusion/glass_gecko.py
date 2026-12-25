"""Ozric Tentacles influence. Guitar and bass trade accents around a moving hat."""
from muse.arrangement import generator, euclidean
from muse.constraints import at, prefer, resolve_to
from muse.performance import Performance, Effects, Breakbeat, Hit
from muse.sections import Section, theme, fragment, reverse, transpose
from muse.song import Song, Theme

score = generator(
    name="Glass Gecko", approach="melody", center=7, shape=0,
    lead="x.xx.x.x", bass="x..x.xx.", bass_variation="x.xx..xx",
    chord_every=2, bass_part="chord tones",
    harmony=(prefer("descending fifths"),),
    melody=(at(4, resolve_to("third")), at(8, resolve_to("root"))),
)

vine = Section("Vine", bars=6)
coil = Section("Coil", bars=4, melody=fragment(theme, 5), shift=2)
climb = Section("Climb", bars=8, melody=transpose(theme, 3), add=".x..x.x.")
dub = Section("Dub", bars=3, attacks=1, drums="kick")
back = Section("Backwards", bars=5, melody=reverse(theme), shift=1)

song = Song(
    keys=("E", "A", "G", "D", "B"), chord_lengths=(2, 1, 2),
    theme=Theme(starts=(0, 2, 4), leap_at=4, leap=(2, 3, 4), endings=(0, 2, 4)),
    rhythms=(score.lead, euclidean(5, 8, rotate=2), "xx.x..xx", "x..xxx.x"),
    forms=((vine, coil, climb, dub, back), (coil, vine, dub, back, climb, vine),
           (back, vine, coil, dub, coil, climb)),
)

performance = Performance(
    tempo=(116, 133), modes=("dorian", "mixolydian", "lydian"),
    voices=("liquid.mood", "../ambient/deep_water.mood"),
    borrow_basses=("berlin_school_bass_1", "post_punk_bass_1"),
    octave_lift=False,
    drums=Breakbeat(mix=.58, hits=(
        Hit("kick", (0, 10, 16, 22), .83),
        Hit("kick", (29,), .52, chance="phrase"),
        Hit("snare", (8, 24), .74),
        Hit("snare", (14, 27, 30), .26, chance="step"),
        Hit("hat", (0, 4), .096, cycle=8),
        Hit("hat", (2, 6), .067, cycle=7, rotate="phrase"),
    )),
    effects=Effects(phaser=.72, slow_sweep=True, echo=1, dotted=.8,
                    echo_mix=.38, feedback=(.34, .53), reverb=.5),
)
