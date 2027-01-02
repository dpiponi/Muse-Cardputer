"""A lilting electronic duet with a reedy lead and plucked replies."""
from muse.arrangement import Counterpoint, VoiceWeights, generator
from muse.constraints import at, prefer, resolve_to
from muse.performance import EchoBend, Effects, FramePattern, Kit, Performance

score = generator(
    name="Paper Satellites", approach="melody", lead="xxxxxxxx", bass="xxxxxxxx",
    chord_every=2, bass_part="chord tones", center=9, shape=2,
    melody=(prefer("stepwise motion"), at(4, resolve_to("third")), at(8, resolve_to("root"))),
)

counterpoint = Counterpoint(pairs=(
    ("x-x.xx..", "x..x..x."),
    ("x.x.x-x.", ".x.x.x.."),
    ("xx.x-xx.", "x.x.x..x"),
    ("x--xx.xx", "x...xx.x"),
    ("xx..x.xx", "x-x..x.."),
))
voice_leading = VoiceWeights(contrary=1.7, similar=.7)

performance = Performance(
    tempo=(82, 101), modes=("dorian", "mixolydian", "major"),
    voices=("reed.mood", "baroque_bass_1"),
    gains=(.48, .21), octave_lift=False,
    drums=FramePattern(centre="x.....x.", rim="...x...x", lilt=1.19, mix=.35),
    kit=Kit(rim="../jungle/rim_click.mood"),
    effects=Effects(echo=1, echo_mix=.35, feedback=(.31, .51), reverb=1,
                    reverb_mix=.27, bend=EchoBend(amount=-.12, every=12)),
)
