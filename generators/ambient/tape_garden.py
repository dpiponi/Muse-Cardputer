"""Fripp & Eno influence. Play into the loop, then leave room for its return."""
from muse.performance import Performance
from muse.arrangement import generator
from muse.constraints import at, prefer, resolve_to

score = generator(
    name="Tape Garden",
    approach="motif",
    lead="x....x..",
    bass="x.......",
    chord_every=2,
    harmony=(prefer("repeated chords"),),
    melody=(at(8, resolve_to("root")),),
    shape=3,
    bass_part="root",
    center=8,
)


def entries(bar):
    """Over 32 bars, move from single swells to pairs and back to silence."""
    if bar % 8 in (3, 6) or bar == 30:
        return "........"
    if 8 <= bar < 24 and bar % 3:
        return "x....x.."
    return "x......."


performance = Performance(
    tempo=(60, 72),
    modes=('lydian', 'dorian', 'minor'),
    voices=('goth_lead_0', 'ambient_bass_1'),
    gains=(0.52, 0.065),
    # Choose a free-running delay per seed. Equal endpoints fix the length.
    tape=True, tape_seconds=(6.5, 10.5), tape_feedback=(.89, .93),
    bars=32,
)
