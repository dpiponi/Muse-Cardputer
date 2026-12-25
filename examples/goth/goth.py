"""Seeded gothic-rock harmony and melody in A minor."""
import muse

SCALE = (57, 59, 60, 62, 64, 65, 67, 68, 69, 71, 72, 74, 76)
CHORDS = ((45, (57, 60, 64)), (41, (53, 57, 60)),
          (38, (50, 53, 57)), (40, (52, 56, 59)), (48, (60, 64, 67)))
CHORD_NAMES = ("Am", "F", "Dm", "E", "C")
CHORD_PCS = tuple(frozenset(n % 12 for n in chord) for _, chord in CHORDS)
# Permitted chord-to-chord movements; the final chord must lead back to Am.
MOVES = ((1, 2, 4), (2, 3, 4), (1, 3, 4), (0,), (1, 2, 3))
BASS_INTERVALS = (0, 7, 12, 7, 0, 7, 12, 7)
KICK_BEATS = (0, 4, 7)
SNARE_BEATS = (2, 6)
EXTRA_KICK = False
GATE_RATIOS = (.92, .64, .78, .55, .90, .64, .78, .50)

@muse.music_rule
def harmony(state):
    position, previous = state
    chord = choose(range(len(CHORDS)))
    assert chord in MOVES[previous]
    if position == 0:
        assert chord == 0
    if position == 3:
        assert 0 in MOVES[chord]
    return ((position + 1) % 4, chord), chord

def progression(seed):
    stream = muse.compose(harmony, (0, 3)).perform(seed ^ 0x474F5448)
    stream.require(1, lambda state: state[0] == 1)
    return tuple(next(stream) for _ in range(4))

@muse.music_rule
def melody(state, chords):
    position, last = state
    pick = choose(range(len(SCALE)))
    note = SCALE[pick]
    assert 0 < abs(note - SCALE[last]) <= 7
    if position % 8 in (0, 4):
        assert note % 12 in CHORD_PCS[chords[(position // 8) % 4]]
    if position % 8 == 7:
        assert note % 12 in CHORD_PCS[chords[((position // 8) + 1) % 4]]
    return ((position + 1) % 32, pick), note

def player(seed, chords):
    stream = muse.compose(melody, (0, 3), chords).perform(seed)
    stream.require(1, lambda state: state[0] == 1)
    return stream
