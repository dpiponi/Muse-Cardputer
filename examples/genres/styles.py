"""Small, configurable genre sketches built on the Muse music model."""
from dataclasses import dataclass
import muse
from zlib import crc32

# Each chord is (name, bass MIDI, pad voicing).
MINOR = (("Am",45,(57,60,64)),("F",41,(53,57,60)),("Dm",38,(50,53,57)),("E",40,(52,56,59)),("C",48,(60,64,67)))
MAJOR = (("C",48,(60,64,67)),("Am",45,(57,60,64)),("F",41,(53,57,60)),("G",43,(55,59,62)),("Em",40,(52,55,59)))
MODAL = (("Am",45,(57,60,64)),("G",43,(55,59,62)),("Dm",38,(50,53,57)),("Em",40,(52,55,59)),("C",48,(60,64,67)))
MINOR_SCALE=(57,59,60,62,64,65,67,68,69,71,72,74,76)
NATURAL=(57,59,60,62,64,65,67,69,71,72,74,76,77)
MAJOR_SCALE=(60,62,64,65,67,69,71,72,74,76,77,79,81)

@muse.music_rule
def harmony(state, moves):
    position, previous = state
    chord = choose(range(len(moves)))
    assert chord in moves[previous]
    if position == 0:
        assert chord == 0
    if position == 3:
        assert 0 in moves[chord]
    return ((position + 1) % 4, chord), chord

@muse.music_rule
def melody(state, scale, chord_pcs, chords, leap):
    position, last = state
    pick = choose(range(len(scale)))
    note = scale[pick]
    assert 0 < abs(note-scale[last]) <= leap
    if position % 8 in (0,4):
        assert note % 12 in chord_pcs[chords[(position//8)%4]]
    if position % 8 == 7:
        assert note % 12 in chord_pcs[chords[((position//8)+1)%4]]
    return ((position+1)%32,pick), note

@dataclass
class Style:
    name: str
    bpm: int
    bank: str
    chord_data: tuple
    scale: tuple
    bass: tuple
    kick: tuple
    snare: tuple
    lead_steps: tuple = tuple(range(8))
    drum_gain: float = 1.0
    lead_gain: float = 1.0
    pad_gain: float = 1.0
    bass_gain: float = 1.0
    leap: int = 7
    gate: tuple = (.8,.52,.62,.48,.83,.52,.66,.40)
    @property
    def CHORDS(self): return tuple((root, notes) for _,root,notes in self.chord_data)
    @property
    def CHORD_NAMES(self): return tuple(name for name,_,_ in self.chord_data)
    @property
    def CHORD_PCS(self): return tuple(frozenset(n%12 for n in notes) for _,_,notes in self.chord_data)
    @property
    def BASS_INTERVALS(self): return self.bass
    @property
    def KICK_BEATS(self): return self.kick
    @property
    def SNARE_BEATS(self): return self.snare
    @property
    def GATE_RATIOS(self): return self.gate
    EXTRA_KICK = False
    # The final chord leads to the tonic; alternatives create different loops.
    moves = ((1,2,4),(2,3,4),(1,3,4),(0,),(1,2,3))
    def progression(self, seed):
        s=muse.compose(harmony,(0,3),self.moves).perform(seed ^ 0x47454e52 ^ crc32(self.name.encode()))
        s.require(1,lambda state: state[0]==1)
        return tuple(next(s) for _ in range(4))
    def player(self,seed,chords):
        s=muse.compose(melody,(0,3),self.scale,self.CHORD_PCS,chords,self.leap).perform(seed ^ crc32(self.name.encode()))
        s.require(1,lambda state: state[0]==1)
        return s

PULSE=(0,7,12,7,0,7,12,7)
ROOTS=(0,0,0,0,0,0,0,0)
OCTAVE=(0,12,0,12,0,12,7,12)
LONG=(.95,.95,.95,.95,.95,.95,.95,.95)
STYLES={
 "darksynth":Style("Darksynth",142,"dark",MINOR,MINOR_SCALE,OCTAVE,(0,2,4,6),(2,6),pad_gain=.45),
 "ambient":Style("Ambient",64,"soft",MODAL,NATURAL,ROOTS,(),(), (0,4),0,.55,1.4,.45,7,LONG),
 "berlin-school":Style("Berlin school",110,"bright",MODAL,NATURAL,OCTAVE,(0,4),(2,6),tuple(range(8)),.55,.8,1,.9,7),
 "chiptune":Style("Chiptune",150,"bright",MAJOR,MAJOR_SCALE,OCTAVE,(0,4),(2,6),tuple(range(8)),.8,1.1,.7,.9,7,(.45,)*8),
 "post-punk":Style("Post-punk",130,"dark",MODAL,NATURAL,PULSE,(0,4,7),(2,6),tuple(range(8)),.9,.8,.6,1.15,7),
 "space-rock":Style("Space rock",96,"soft",MODAL,NATURAL,ROOTS,(0,4),(2,6), (0,2,4,6),.6,.75,1.3,.7,7,LONG),
 "baroque":Style("Baroque-inspired",110,"bright",MINOR,MINOR_SCALE,PULSE,(),(),tuple(range(8)),0,1,.8,.8,5,(.65,)*8),
}

MOVE_VARIANTS = (
 ((1,2,4),(2,3,4),(1,3,4),(0,),(1,2,3)),
 ((1,4),(3,4),(1,3),(0,),(2,3)),
 ((2,4),(2,3),(3,4),(0,),(1,3)),
)
original_indices={"darksynth":0,"ambient":2,"berlin-school":3,"chiptune":4,"post-punk":7,"space-rock":8,"baroque":9}
for key, style in STYLES.items():
    style.moves = MOVE_VARIANTS[original_indices[key] % len(MOVE_VARIANTS)]
    style.bank = key

def arrange(style, notes):
    key=next(k for k,v in STYLES.items() if v is style)
    masks={"darksynth": (0,3,4,6),
      "ambient": (0,1,2,3), "berlin-school": tuple(range(8)),
      "chiptune": tuple(range(8)),
      "post-punk": (0,2,3,5,6),
      "space-rock": (0,1,2,4,5,6), "baroque": tuple(range(8))}
    bass_masks={"ambient": (0,1,2,3,4,5,6),
      "space-rock": (0,1,2,3,4,5,6),
      "post-punk": (0,1,2,4,5,6,7)}
    held=None
    for e in notes:
        t=e['tick']; step=t%8; bar=t//8; chord=e['chord_midi']
        e['lead_active']=step in masks[key]
        e['bass_active']=step in bass_masks.get(key,tuple(range(8)))
        e['play_melody_midi']=e['melody_midi']
        e['play_bass_midi']=e['bass_midi']+style.bass[step]
        e['pad_midi']=list(chord)
        if key in ('ambient','space-rock'):
            if step==0: held=e['melody_midi']
            e['play_melody_midi']=held
            e['play_bass_midi']=e['bass_midi']
        elif key=='berlin-school':
            e['play_melody_midi']=chord[(0,1,2,1,0,2,1,2)[step]]+12
        elif key=='chiptune':
            e['play_melody_midi']=e['melody_midi']+12
        elif key=='post-punk':
            e['play_melody_midi']=e['melody_midi']-12
            e['play_bass_midi']=e['bass_midi']+(0,7,12,0,7,12,7,0)[step]
        elif key=='baroque':
            e['play_bass_midi']=chord[(0,2,1,0,1,2,0,2)[step]]-12
        if key in ('ambient','space-rock') and bar==0: e['lead_active']=False
    return notes

for style in STYLES.values():
    style.arrange = lambda notes, style=style: arrange(style, notes)

STYLES['ambient'].hat_beats=()
STYLES['space-rock'].hat_beats=(2,6)
STYLES['baroque'].hat_beats=()
STYLES['berlin-school'].hat_beats=(1,3,5,7)
STYLES['baroque'].pad_gain=.15
STYLES['ambient'].pad_gain=1.8
STYLES['berlin-school'].pad_gain=.45
STYLES['chiptune'].pad_gain=.35

for name in ('ambient', 'space-rock'):
    STYLES[name].tie_notes = True
