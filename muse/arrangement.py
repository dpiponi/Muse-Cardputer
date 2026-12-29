"""A small, declarative vocabulary for the compact C music engine."""
from dataclasses import dataclass
from .constraints import Settings, compile_rules


@dataclass(frozen=True)
class PermutationRows:
    """Ring each note once per row; close by applying one allowed change."""
    notes: tuple
    changes: tuple
    rows: int
    gap: int = 1

    def __post_init__(self):
        if (not isinstance(self.notes, tuple) or not 3 <= len(self.notes) <= 6
                or not all(type(n) is int and 48 <= n <= 99 for n in self.notes)
                or len(set(self.notes)) != len(self.notes)):
            raise ValueError("Give 3 to 6 distinct MIDI notes in rounds order")
        if type(self.rows) is not int or not 3 <= self.rows <= 32:
            raise ValueError("Use 3 to 32 distinct rows per block")
        if type(self.gap) is not int or not 0 <= self.gap <= 4:
            raise ValueError("The gap is 0 to 4 eighth notes")
        if (not isinstance(self.changes, tuple) or not 2 <= len(self.changes) <= 12
                or not all(isinstance(move, tuple) and move and
                           all(type(place) is int and 1 <= place < len(self.notes) for place in move)
                           and all(b-a > 1 for a,b in zip(move, move[1:]))
                           for move in self.changes)
                or len(set(self.changes)) != len(self.changes)):
            raise ValueError("Give distinct changes as tuples of nonoverlapping swap places, starting at 1")

APPROACHES = {"melody": "FLOW", "motif": "MOTIF", "arpeggio": "ARPEGGIO"}
BASS_PARTS = {"root": 0, "driving": 1, "chord tones": 2, "octave canon": "OCTAVE_CANON",
              "contrary answer": "CONTRARY_ANSWER", "complete triads": "COMPLETE_TRIADS"}

@dataclass(frozen=True)
class Generator:
    name: str
    approach: str
    lead: str
    bass: str
    chord_every: int
    shape: int
    bass_part: str
    center: int
    lead_variation: str
    bass_variation: str
    chord_goals: tuple
    melody_goals: tuple
    settings: Settings

def euclidean(pulses, steps=8, rotate=0):
    """Spread pulses evenly; rotate moves the pattern right by that many steps."""
    if type(steps) is not int or not 1 <= steps <= 64:
        raise ValueError("steps must be between 1 and 64")
    if type(pulses) is not int or not 0 <= pulses <= steps:
        raise ValueError("pulses must be between zero and steps")
    if type(rotate) is not int:
        raise ValueError("rotate must be an integer")
    pattern = "".join("x" if (i * pulses) % steps < pulses else "."
                      for i in range(steps))
    shift = rotate % steps
    return pattern[-shift:] + pattern[:-shift] if shift else pattern

def generator(*, name, approach, lead, bass, chord_every, shape, bass_part, center,
              lead_variation=None, bass_variation=None, require_chord=None, require_note=None,
              melody=(), harmony=()):
    """Describe an eight-step arrangement. x plays a note; . is a rest."""
    if not isinstance(name, str) or not name or len(name) > 40 or not name.isascii() or any(c in name for c in '\"\\\n\r'):
        raise ValueError("name must be short, plain ASCII text")
    if approach not in APPROACHES or bass_part not in BASS_PARTS:
        raise ValueError("unknown approach or bass part")
    if lead_variation is None:
        lead_variation = lead
    if bass_variation is None:
        bass_variation = bass
    for rhythm in (lead, bass, lead_variation, bass_variation):
        if not isinstance(rhythm, str) or len(rhythm) != 8 or set(rhythm) - {"x", "."}:
            raise ValueError("rhythms must contain exactly eight x or . characters")
    if type(chord_every) is not int or not 1 <= chord_every <= 255:
        raise ValueError("chord_every must be between 1 and 255 bars")
    if type(shape) is not int or not 0 <= shape <= 3:
        raise ValueError("shape must be between 0 and 3")
    if type(center) is not int or not 0 <= center <= 17:
        raise ValueError("center must be a scale position between 0 and 17")
    notes_by_bar, chords_by_bar, settings = compile_rules(melody, harmony)
    if notes_by_bar:
        if require_note is not None:
            raise ValueError("use either melody destinations or require_note")
        require_note = notes_by_bar
    if chords_by_bar:
        if require_chord is not None:
            raise ValueError("use either harmony destinations or require_chord")
        require_chord = chords_by_bar
    # One-based bars. A phrase takes eight bars, or eight changes for
    # longer/irregular chord durations that don't divide eight.
    changes = 8 // chord_every if chord_every in (1, 2) else 8
    goals = [0] * changes
    goals[0] = 1  # chord zero (home), encoded one above the wildcard
    for bar, chord in (require_chord or {}).items():
        if (type(bar) is not int or bar < 2 or bar > changes * chord_every
                or (bar - 1) % chord_every):
            raise ValueError("choose a chord change after bar one within the phrase")
        if type(chord) is not int or not 0 <= chord <= 4:
            raise ValueError("chord must be a palette index from 0 to 4")
        goals[(bar - 1) // chord_every] = chord + 1
    # The last sounding lead note in each requested bar.
    notes = [0] * 8
    tones = {"root": 1, "third": 2, "fifth": 3}
    if require_note is None:
        require_note = {8: "root"}
    if not isinstance(require_note, dict):
        raise ValueError("require_note maps bar numbers to chord tones")
    for bar, tone in require_note.items():
        if type(bar) is not int or not 1 <= bar <= 8 or tone not in tones:
            raise ValueError("use bars 1 to 8 and root, third or fifth")
        if "x" not in lead or "x" not in lead_variation:
            raise ValueError("a required note needs a lead attack in both rhythms")
        notes[bar - 1] = tones[tone]
    return Generator(name, approach, lead, bass, chord_every, shape, bass_part, center,
                     lead_variation, bass_variation, tuple(goals), tuple(notes), settings)

def rhythm_mask(rhythm):
    return sum(1 << step for step, symbol in enumerate(rhythm) if symbol == "x")


@dataclass(frozen=True)
class Counterpoint:
    """Pairs of one-bar rhythms. x attacks, - continues, . rests.

    The upper voice plays the first rhythm and then the second.
    The lower voice takes the opposite role, or follows a bar later in canon.
    """
    pairs: tuple

    def __post_init__(self):
        if not 1 <= len(self.pairs) <= 32:
            raise ValueError("Supply 1 to 32 rhythm pairs")
        for busy, sparse in self.pairs:
            for line in (busy, sparse):
                if len(line) != 8 or set(line) - set("x-.") or line[0] == "-" or ".-" in line:
                    raise ValueError("Use eight steps and tie only a sounding note")
            if not busy.count("x") > sparse.count("x") > 0:
                raise ValueError("The first rhythm must have more attacks than the second")


@dataclass(frozen=True)
class VoiceWeights:
    """Relative chances when fitting a melody to a known lower part."""
    contrary: float = 2.4
    similar: float = .72
    parallel_perfect: float = .035
    perfect: float = .55
    passing: float = .15
    accented_dissonance: float = .008
    too_close: float = .002
    separation: int = 3

    def __post_init__(self):
        if type(self.separation) is not int or not 1 <= self.separation <= 12:
            raise ValueError("Choose a separation in semitones from 1 to 12")
        for name, weight in vars(self).items():
            if name != "separation" and not .001 <= weight <= 4:
                raise ValueError("Voice weights must be between .001 and 4")


@dataclass(frozen=True)
class BassCosts:
    """Penalties for a solved lower voice. Smaller totals win."""
    centre: int = 49
    separation: int = 3
    variation: int = 8
    leap_after: int = 7
    leap: int = 9
    repeat: int = 14
    similar: int = 16
    parallel_perfect: int = 35
    perfect: int = 3
    dissonance: int = 9

    def __post_init__(self):
        if not all(type(v) is int and 0 <= v <= 255 for v in vars(self).values()):
            raise ValueError("Use whole numbers from 0 to 255 for bass costs")
        # The lowest subject pitch is 53. Keep all of 36..47 available.
        if not 36 <= self.centre <= 59 or not 1 <= self.separation <= 6:
            raise ValueError("Use a bass centre of 36..59 and separation of 1..6")
