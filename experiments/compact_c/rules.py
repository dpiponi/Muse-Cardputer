"""Small independent decision models; built on the host, sampled in C."""
import muse

MOVES=((0,1,2,4),(2,3,4),(1,3,4),(0,1),(1,2,3))
@muse.music_rule
def harmony(state):
    chord=choose(range(5))
    assert chord in MOVES[state]
    return chord,chord

@muse.music_rule
def motion(state):
    value=choose(range(7))
    # Avoid two wide leaps in the same direction in succession.
    assert not (state==0 and value==0)
    assert not (state==6 and value==6)
    return value,value

@muse.music_rule
def sections(state):
    section=choose(range(3))
    return section,section

# Separate, compact harmonic processes for motif- and arpeggio-led music.
VAMP_MOVES=((0,0,1,2,4),(0,1,1,2,4),(0,1,2,2,3),(0,1,3,4),(0,1,2,4,4))
DRIVE_MOVES=((1,2,4),(2,3,4),(1,3,4),(0,0,1),(0,1,2,3))

@muse.music_rule
def harmony_vamp(state):
    chord=choose(VAMP_MOVES[state])
    return chord,chord

@muse.music_rule
def harmony_drive(state):
    chord=choose(DRIVE_MOVES[state])
    return chord,chord
