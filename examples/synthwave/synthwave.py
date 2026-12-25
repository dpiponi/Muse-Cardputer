"""Muse rules for a restrained A-minor synthwave melody."""
import muse

# Melody, harmony, and timing are intentionally distinct. The Muse process
# chooses every pitch under the voice-leading and harmonic constraints below.
SCALE = (60,62,64,65,67,69,71,72,74,76,77,79,81)
CHORDS = ((57,(57,60,64)),(53,(53,57,60)),(48,(60,64,67)),(55,(55,59,62)))
CHORD_PCS = tuple(frozenset(n%12 for n in voicing) for _,voicing in CHORDS)

@muse.music_rule
def melody(state):
    position, last = state
    pick = choose(range(len(SCALE)))
    note = SCALE[pick]
    previous = SCALE[last]
    # Limit melodic leaps. Strong beats agree with the current chord.
    assert 0 < abs(note-previous) <= 7
    if position % 8 in (0,4):
        assert note % 12 in CHORD_PCS[(position//8)%4]
    if position % 8 == 7:
        assert note % 12 in CHORD_PCS[((position//8)+1)%4]
    return ((position+1)%32, pick), note

def player(seed):
    model=muse.compose(melody,(0,5))
    stream=model.perform(seed)
    # Start the performance on the first beat of the progression.
    stream.require(1, lambda state: state[0] == 1)
    return stream

BASS_INTERVALS = (0, 0, 0, 0, 12, 0, 7, 0)
KICK_BEATS = (0, 4)
SNARE_BEATS = (2, 6)
EXTRA_KICK = True
