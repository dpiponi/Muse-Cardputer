"""An angular guitar riff over a seven-eighth drum cycle grouped 2+2+3."""
from muse.arrangement import generator
from muse.constraints import at, resolve_to
from muse.performance import Breakbeat, Effects, Hit, Kit, Performance
from muse.sections import Section, fragment, invert, theme, transpose
from muse.song import Song, Theme

score = generator(
    name="Seventh Gear", approach="motif", lead="xxx.xx.x", bass="x.x.xx..",
    chord_every=2, shape=1, bass_part="driving", center=7,
    melody=(at(8, resolve_to("root")),),
)
riff = Section("Ratchet", bars=7, picking="mxm.mmx.", melody=fragment(theme, 5))
reply = Section("Upshift", bars=7, picking="x.mxx.mx", melody=invert(theme))
air = Section("Dropout", bars=2, drums="off", bass="off", attacks=2)
out = Section("Open riff", bars=7, melody=transpose(theme, 2))

source = Song(
    keys=("D", "E", "G", "A"),
    chord_lengths=(2,),
    theme=Theme(starts=(0, 2, 4), endings=(0, 2, 4), max_step=2, leap_at=3, leap=(3, 4, 5)),
    rhythms=(score.lead, "xx.x.xxx", "x.xxx.xx"),
    forms=((riff, reply, air, riff, out), (reply, air, out, riff, reply), (out, riff, air, reply)),
)

# The drum cycle is 28 thirty-second steps. The chord clock keeps
# its eight-eighth bars, so the accents shift across the riff.
drums = Breakbeat(hits=(
    Hit("kick", (0, 8, 16, 22), .85, cycle=28),
    Hit("snare", (4, 12, 24), .68, cycle=28),
    Hit("hat", (0, 4, 8, 12, 16, 20, 24), .12, cycle=28),
    Hit("snare", (25, 26, 27), .24, cycle=28, chance="phrase", ramp=.12),
), mix=.53)

performance = Performance(
    tempo=(108, 132), modes=("minor", "dorian", "phrygian"),
    voices=("valve_guitar.mood", "post_punk_bass_1"),
    borrow_basses=("goth_bass_2",),
    drums=drums, kit=Kit(snare="../kits/relay_snare.mood"),
    effects=Effects(route="lead", phaser=.65, slow_sweep=True, reverb=1, reverb_mix=.21),
)
