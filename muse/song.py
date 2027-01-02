"""Optional song-length choices. Python proves hook paths, C samples them."""
from dataclasses import dataclass
from .sections import LETTERS, Section

KEYS = "C C# D Eb E F F# G Ab A Bb B".split()


@dataclass(frozen=True)
class Theme:
    # Eight consecutive scale positions, numbered from zero.
    starts: tuple = (0, 2, 4)
    endings: tuple = (0, 4)
    max_step: int = 2
    leap_at: int = 3  # one-based note number
    leap: tuple = (3, 4)

    def routes(self):
        """For each note and predecessor, keep moves that can still finish."""
        for group in (self.starts, self.endings, self.leap):
            if not group or any(type(n) is not int or not 0 <= n <= 7 for n in group):
                raise ValueError("Theme degrees and leaps must be in 0..7")
        if type(self.leap_at) is not int or type(self.max_step) is not int:
            raise ValueError("Use integer step limits and leap positions")
        if not 2 <= self.leap_at <= 8 or not 1 <= self.max_step <= 7:
            raise ValueError("Invalid leap position or step limit")
        reachable = set(self.endings)
        rows = []
        for note in range(8, 1, -1):
            distances = self.leap if note == self.leap_at else range(1, self.max_step + 1)
            row = [sum(1 << b for b in reachable if abs(a - b) in distances)
                   for a in range(8)]
            rows.append(row)
            reachable = {a for a, mask in enumerate(row) if mask}
        first = sum(1 << a for a in reachable.intersection(self.starts))
        if not first:
            raise ValueError("No theme can reach the requested ending")
        return first, rows[::-1]


@dataclass(frozen=True)
class WrittenTheme:
    """Eight target scale degrees. Give alternatives at any position."""
    notes: tuple

    def routes(self):
        if not isinstance(self.notes, tuple) or len(self.notes) != 8:
            raise ValueError("Write eight theme notes, from tonic (0) to octave (7)")
        masks = []
        for position, note in enumerate(self.notes, 1):
            choices = note if isinstance(note, tuple) else (note,)
            if not choices or any(type(n) is not int or not 0 <= n <= 7 for n in choices):
                raise ValueError(f"Theme note {position} needs a degree or choices in 0..7")
            masks.append(sum(1 << n for n in set(choices)))
        # Each written position is independent of the preceding note.
        return masks[0], [[mask] * 8 for mask in masks[1:]]


@dataclass(frozen=True)
class Song:
    theme: Theme | WrittenTheme
    keys: tuple
    chord_lengths: tuple
    rhythms: tuple
    forms: tuple
    pulses: tuple = ()
    lead_pitch_classes: tuple = ()

    def __post_init__(self):
        if not isinstance(self.theme, (Theme, WrittenTheme)):
            raise ValueError("Use Theme(...) or WrittenTheme((...)) for the song subject")
        self.theme.routes()
        if (not isinstance(self.lead_pitch_classes, tuple)
                or any(type(note) is not int or not 0 <= note < 12
                       for note in self.lead_pitch_classes)
                or len(set(self.lead_pitch_classes)) != len(self.lead_pitch_classes)):
            raise ValueError("Give distinct lead pitch classes as semitone offsets from the tonic")
        for choices in (self.keys, self.chord_lengths, self.rhythms, self.forms):
            if not 1 <= len(choices) <= 32:
                raise ValueError("Give each song setting 1 to 32 choices")
        if set(self.keys) - set(KEYS) or any(type(n) is not int or n not in (1, 2) for n in self.chord_lengths):
            raise ValueError("Unknown key or chord duration")
        for rhythm in self.rhythms:
            if len(rhythm) != 8 or set(rhythm) - set("x.") or "x" not in rhythm:
                raise ValueError("Write eight lead steps including at least one attack")
        if len(self.pulses) > 32:
            raise ValueError("At most 32 bass pulses")
        for pulse in self.pulses:
            if len(pulse) != 16 or set(pulse) - set("ro.") or "r" not in pulse:
                raise ValueError("Write sixteen bass steps using root r, octave o and rest .")
        for form in self.forms:
            if isinstance(form, str):
                if not 1 <= len(form) <= 32 or set(form) - LETTERS.keys() or "A" not in form:
                    raise ValueError("Use section letters ABLDRVCF and include the A theme")
            elif (not isinstance(form, tuple) or not 1 <= len(form) <= 32
                  or not all(isinstance(part, Section) for part in form)):
                raise ValueError("Use a tuple of 1..32 Sections for each form")
            elif not self.pulses and any(s.bass == "double" for s in form):
                raise ValueError("Double time needs a pulse bass")



@dataclass(frozen=True)
class Figures:
    """A score's contour interprets each line. A seed picks two different lines."""
    lines: tuple
    keys: tuple
    rhythms: tuple
    bass: tuple
    forms: tuple
    bars_per_part: int = 4

    def __post_init__(self):
        if not 2 <= len(self.lines) <= 8:
            raise ValueError("Give two to eight figures")
        if any(len(line) != 8 or any(type(n) is not int or abs(n) > 17 for n in line)
               for line in self.lines) or len(set(self.lines)) != len(self.lines):
            raise ValueError("Each figure needs eight scale offsets and must be distinct")
        for choices in (self.keys, self.rhythms, self.bass, self.forms):
            if not 1 <= len(choices) <= 32:
                raise ValueError("Give one to 32 choices per setting")
        if set(self.keys) - set(KEYS):
            raise ValueError("Unknown key")
        for rhythm in (*self.rhythms, *self.bass):
            if len(rhythm) != 8 or set(rhythm) - set("x.") or "x" not in rhythm:
                raise ValueError("Expected eight steps and at least one attack")
        if type(self.bars_per_part) is not int or self.bars_per_part not in (1, 2, 4, 8, 16):
            raise ValueError("Choose 1, 2, 4, 8 or 16 bars per part")
        for form in self.forms:
            if not 2 <= len(form) <= 32 or form[0] != "A" or set(form) != {"A", "B"}:
                raise ValueError("Start with A and use both A and B")
