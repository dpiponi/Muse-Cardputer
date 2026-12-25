"""A stripped one-drop version. Throw the rim into a spring and let the bass answer."""
from muse.arrangement import generator
from muse.constraints import at, prefer, resolve_to
from muse.performance import Effects, Groove, Kit, Performance
from muse.sections import Section, theme, fragment, reverse
from muse.song import Song, Theme

score = generator(
    name="Version Pressure", approach="motif", center=6, shape=0,
    lead=".x.x.x.x", bass="xxxxxxxx", bass_part="root", chord_every=2,
    harmony=(prefer("repeated chords"),), melody=(at(8, resolve_to("root")),),
)

chop = Section("Skank", bars=6, melody=fragment(theme, 3))
bass = Section("Bass alone", bars=2, keep="........", drums="off")
rim = Section("Rim", bars=4, keep="........")
answer = Section("Answer", bars=4, melody=reverse(theme), keep="...x...x")
air = Section("Air", bars=2, bass="off", attacks=1)

song = Song(
    keys=("D", "E", "G", "A", "C"), chord_lengths=(2, 2, 1),
    theme=Theme(starts=(0, 2, 4), leap_at=4, leap=(2, 3), endings=(0, 4)),
    rhythms=(score.lead, ".x...x.x", "...x.x.x", ".x.x...x"),
    pulses=("r.....r..o..r.r.", "r..r..o...r..r..", "..r.r..o..r...r.", "r....r..r..o.r.."),
    forms=((chop, bass, rim, answer, air, chop), (rim, answer, chop, air, bass, chop),
           (answer, chop, bass, chop, rim, air, answer)),
)

performance = Performance(
    tempo=(68, 79), modes=("dorian", "minor", "mixolydian"),
    voices=("../ambient/harbour_organ.mood", "belly.mood"),
    borrow_leads=("progressive_techno_lead_2",), borrow_basses=("../ambient/deep_water.mood",),
    pulse_bass=True, octave_lift=False, hold="pitch",
    drums=Groove(kick="....x.......x..x", snare="....x.....o.x.o.",
                 hats=".x.o.x.o.x...x..", kick_level=.59, snare_level=.85,
                 ghost_level=.55, hat_level=.085, mix=.63),
    kit=Kit(snare="../ambient/rim.mood"),
    # Send the one-drop on bar one and only the ghost rim on bar two.
    effects=Effects(route="drums", patch="tank.mood", order=("echo", "patch"),
                    echo=1, echo_mix=.69, throws="....x.....x.....",
                    ride=(.45, .68, .93, .31), damping=.68),
)
