"""Three djembe strokes, with a changing reply and short fills."""
from muse.arrangement import generator
from muse.constraints import at, chord, prefer, resolve_to
from muse.performance import Breakbeat, Effects, Hit, Kit, Performance

score = generator(
    name="Djembe Circle", approach="arpeggio",
    lead=".x...x.x", bass="x...x...",
    harmony=(prefer("descending fifths"), at(5, chord(0))),
    melody=(at(4, resolve_to("third")), at(8, resolve_to("root"))),
    chord_every=2, shape=0, bass_part="chord tones", center=8,
)

# The scheduler's kick, snare and hat lanes play bass, tone and slap.
bass_strokes = (
    Hit("kick", (0, 12, 22), .88),
    Hit("kick", (28,), .54, chance="phrase"),
)
open_tones = (
    Hit("snare", (4, 10, 16, 24), .7),
    Hit("snare", (6, 18), .42, chance="step"),
)
slaps = (
    Hit("hat", (8, 20, 26), .87),
    Hit("hat", (28, 29, 31), .38, ramp=.13, every=4),
)

performance = Performance(
    tempo=(88, 122),
    modes=("major",) * 3,
    voices=("djembe_tone.mood", "djembe_bass.mood"),
    gains=(.19, .16),
    drums=Breakbeat(hits=bass_strokes + open_tones + slaps, phrase_bars=2, mix=.9),
    kit=Kit(kick="djembe_bass.mood", snare="djembe_tone.mood", hat="djembe_slap.mood"),
    effects=Effects(route="master", reverb=1, reverb_mix=.16),
)
