"""Build-time performance choices. Probabilities run from 0 (never) to 1 (always)."""
from dataclasses import dataclass
import re

MODES = "mixed minor major phrygian harmonic_minor dorian mixolydian lydian".split()
VARIATIONS = ("none", "bar", "four steps", "slow", "step", "gentle bar", "two bars")
DRUMS = "none pattern".split()
NOISE = ("none", "ritual", "wash", "static")
HOLD = ("none", "pitch", "legato", "pedal")


@dataclass(frozen=True)
class Swell:
    """A repeating crescendo and diminuendo, measured in bars."""
    rise: int
    fall: int
    floor: float
    peak: float = 1

    def __post_init__(self):
        if (not all(type(n) is int and 1 <= n <= 255 for n in (self.rise, self.fall))
                or not 0 <= self.floor <= self.peak <= 4):
            raise ValueError("Use 1..255 bars and rising levels within 0..4")


@dataclass(frozen=True)
class Hit:
    """A 32nd-note rule. Later matches replace earlier hits on that drum."""
    drum: str
    steps: tuple
    level: float
    cycle: int = 32
    rotate: str = "none"
    every: int = 1
    chance: str = "always"
    ramp: float = 0

    def __post_init__(self):
        if self.drum not in ("kick", "snare", "hat"):
            raise ValueError("Unknown drum")
        if (type(self.cycle) is not int or not 1 <= self.cycle <= 32
                or not isinstance(self.steps, tuple) or not self.steps
                or any(type(i) is not int or not 0 <= i < self.cycle for i in self.steps)):
            raise ValueError("Steps must fall inside a cycle of 1..32 subdivisions")
        if type(self.every) is not int or not 1 <= self.every <= 255:
            raise ValueError("Use 1..255 bars")
        if self.rotate not in ("none", "seed", "phrase"):
            raise ValueError("Unknown loop rotation")
        if self.chance not in ("always", "step", "phrase", "early", "late"):
            raise ValueError("Unknown hit condition")
        if not (0 <= self.level <= 1 and 0 <= self.level+self.ramp*(max(self.steps)-min(self.steps)) <= 1):
            raise ValueError("Hit levels must stay in 0..1")


@dataclass(frozen=True)
class Kit:
    """Optional Moodler voices independent of the rhythm writer."""
    kick: str = ""
    snare: str = ""
    hat: str = ""
    steel: str = ""
    centre: str = ""
    rim: str = ""

    def __post_init__(self):
        for name in vars(self).values():
            if not isinstance(name, str) or (name and not name.endswith(".mood")):
                raise ValueError("Use a .mood file for each custom hit")


def _hit_rules(hits):
    return (isinstance(hits, tuple) and len(hits) <= 255
            and all(isinstance(hit, Hit) for hit in hits))


@dataclass(frozen=True)
class DrumSection:
    """A named span of bars. Each visit chooses one phrase (tuple of Hit rules)."""
    name: str
    bars: int
    phrases: tuple

    def __post_init__(self):
        if (not isinstance(self.name, str) or not self.name.strip()
                or type(self.bars) is not int or not 1 <= self.bars <= 32
                or not isinstance(self.phrases, tuple) or not 1 <= len(self.phrases) <= 16
                or not all(_hit_rules(phrase) for phrase in self.phrases)):
            raise ValueError("Give a name, 1..32 bars and 1..16 tuples of Hit rules")


@dataclass(frozen=True)
class Breakbeat:
    hits: tuple
    sweep: int = 87
    phrase_bars: int = 2
    wow: float = 0
    flutter: float = 0
    mix: float = .65
    form: tuple = ()

    def __post_init__(self):
        if (not _hit_rules(self.hits) or not (self.hits or self.form)
                or not all(type(n) is int and 1 <= n <= 255 for n in (self.sweep, self.phrase_bars))
                or not 0 <= self.mix <= 1 or not 0 <= self.wow <= .1 or not 0 <= self.flutter <= .1):
            raise ValueError("Invalid breakbeat")
        if (not isinstance(self.form, tuple) or len(self.form) > 16
                or not all(isinstance(section, DrumSection) for section in self.form)):
            raise ValueError("Give up to 16 DrumSection objects in a tuple")


@dataclass(frozen=True)
class Metal:
    """Steel percussion. Frequencies are in Hz, decay is per sample."""
    frequency: float
    sweep: int = 115
    rotate: bool = False
    level: float = .105
    decay: float = .9986
    fill_every: int = 4
    ghost: float = .45
    tap: float = .48
    hat: float = .13
    mix: float = .72

    def __post_init__(self):
        if (not 1 <= self.frequency <= 20000 or type(self.rotate) is not bool
                or not all(type(n) is int and 1 <= n <= 255 for n in (self.sweep, self.fill_every))
                or not all(0 <= x <= 1 for x in (self.level, self.ghost, self.tap, self.hat, self.mix))
                or not 0 < self.decay < 1):
            raise ValueError("Invalid metal percussion")


@dataclass(frozen=True)
class EchoBend:
    """Change the delay by a signed fraction for a beat, then glide back."""
    amount: float
    every: int = 8

    def __post_init__(self):
        if type(self.amount) not in (int, float) or not -.45 <= self.amount <= .45 or not self.amount:
            raise ValueError("Use a nonzero echo bend from -.45 to .45")
        if type(self.every) is not int or not 2 <= self.every <= 64:
            raise ValueError("Space echo bends 2 to 64 bars apart")


@dataclass(frozen=True)
class Effects:
    chorus: float = 0
    phaser: float = 0
    echo: float = 0
    reverb: float = 0
    tremolo: float = 0
    saturation: float = 0
    dotted: float = 0
    tremolo_beats: int = 2
    bass_drive: bool = False
    slow_sweep: bool = False
    echo_mix: float = 0
    reverb_mix: float = 0
    route: str = "lead"
    patch: str = ""
    mix: float = 1
    order: tuple = ()
    feedback: tuple = (.28, .44)
    throws: str = ""
    ride: tuple = ()
    damping: float = 0
    loop_seconds: tuple = ()
    bend: EchoBend | None = None
    reverb_decay: float = 0

    def __post_init__(self):
        if not isinstance(self.throws, str) or not isinstance(self.ride, tuple) or not isinstance(self.loop_seconds, tuple):
            raise ValueError("Use a throw string and tuples for ride and loop_seconds")
        if self.throws:
            _line(self.throws, "x.")
        if self.ride and (not 2 <= len(self.ride) <= 16 or
                          not all(type(x) in (float, int) and 0 <= x <= .98 for x in self.ride)):
            raise ValueError("Give 2–16 feedback targets from 0 to .98")
        if self.loop_seconds and (len(self.loop_seconds) != 2 or
                not all(type(x) in (float, int) for x in self.loop_seconds)
                or not .1 <= self.loop_seconds[0] <= self.loop_seconds[1] <= 24 or self.dotted):
            raise ValueError("Use .1–24 seconds for a free-running loop without dotted timing")
        if (self.throws or self.ride or self.damping or self.loop_seconds) and not self.echo:
            raise ValueError("Delay automation needs echo")
        if self.bend is not None and (not isinstance(self.bend, EchoBend)
                                      or not self.echo or self.loop_seconds):
            raise ValueError("Use EchoBend with a tempo-synced echo")
        if (type(self.reverb_decay) not in (int, float) or not 0 <= self.reverb_decay <= .90
                or (self.reverb_decay and not self.reverb)):
            raise ValueError("Use reverb_decay up to .90 with reverb")
        if self.route not in ("lead", "bass", "drums", "master"):
            raise ValueError("Route effects to lead, bass, drums or master")
        if self.route != "lead" and self.bass_drive:
            raise ValueError("Extra bass drive requires lead routing")
        if (not isinstance(self.feedback, tuple) or len(self.feedback) != 2
                or not all(type(x) in (float, int) for x in self.feedback)
                or not 0 <= self.feedback[0] <= self.feedback[1] <= .95):
            raise ValueError("Echo feedback needs a low and high value in 0..0.95")
        if not isinstance(self.patch, str) or (self.patch and not self.patch.endswith(".mood")):
            raise ValueError("Use a .mood file for the effect patch")
        active = {name for name in ("patch", "saturation", "tremolo", "chorus", "phaser", "echo", "reverb")
                  if getattr(self, name)}
        if not isinstance(self.order, tuple) or (self.order and
                (len(self.order) != len(active) or set(self.order) != active)):
            raise ValueError("List each enabled effect exactly once in order")
        self._validate_levels()

    def _validate_levels(self):
        for key, value in vars(self).items():
            if key in ("order", "route", "feedback", "patch", "throws", "ride", "loop_seconds", "bend"):
                continue
            if key == "tremolo_beats":
                if type(value) is not int or not 1 <= value <= 255:
                    raise ValueError(key)
            elif not 0 <= value <= 1:
                raise ValueError(key)
        if self.chorus and self.phaser:
            raise ValueError("Choose one modulation effect")
        if self.slow_sweep and not self.phaser:
            raise ValueError("Slow sweep needs phaser")


def _line(text, symbols):
    if not isinstance(text, str) or len(text) not in (8, 16, 32) or set(text) - set(symbols):
        raise ValueError(f"Write 8, 16 or 32 eighths using {symbols}")


@dataclass(frozen=True)
class Groove:
    """Each line repeats independently. o is a softer snare or hat."""
    kick: str
    snare: str = "........"
    hats: str = "........"
    kick_level: float = 1
    snare_level: float = 1
    ghost_level: float = .38
    hat_level: float = .095
    soft_hat: float = .045
    sweep: int = 95
    mix: float = .65
    duck: bool = False
    kick_patch: str = ""
    snare_patch: str = ""
    hat_patch: str = ""

    def __post_init__(self):
        for path in (self.kick_patch, self.snare_patch, self.hat_patch):
            if not isinstance(path, str) or (path and not path.endswith(".mood")):
                raise ValueError("Use a .mood path for each custom drum")
        _line(self.kick, "x.")
        _line(self.snare, "xo.")
        _line(self.hats, "xo.")
        for value in (self.kick_level, self.snare_level, self.ghost_level,
                      self.hat_level, self.soft_hat, self.mix):
            if not 0 <= value <= 1:
                raise ValueError("Drum levels must be in 0..1")
        if type(self.sweep) is not int or not 1 <= self.sweep <= 255 or type(self.duck) is not bool:
            raise ValueError("Use an integer sweep in 1..255 and a boolean duck")


@dataclass(frozen=True)
class FramePattern:
    """Frame drum strokes. Lilt stretches the first eighth of every pair."""
    centre: str
    rim: str
    lilt: float = 1
    mix: float = .48

    def __post_init__(self):
        _line(self.centre, "x.")
        _line(self.rim, "x.")
        if any(self.centre[i % len(self.centre)] == self.rim[i % len(self.rim)] == "x"
               for i in range(32)):
            raise ValueError("A frame drum cannot play rim and centre together")
        if not .5 <= self.lilt <= 1.5 or not 0 <= self.mix <= 1:
            raise ValueError("Expected lilt in 0.5..1.5 and mix in 0..1")


def _patch_name(name, role):
    return isinstance(name, str) and (name.endswith(".mood") or
            re.fullmatch(rf"[a-z][a-z0-9_]*_{role}_[0-9]+", name))


@dataclass(frozen=True)
class Pad:
    """Three sustained notes. Each x in bars enables one bar."""
    patch: str
    level: float = .1
    voicing: str = "triad"
    bars: str = "xxxxxxxx"

    def __post_init__(self):
        if not isinstance(self.patch, str) or not self.patch.endswith(".mood"):
            raise ValueError("Choose a .mood patch for the pad")
        if not 0 < self.level <= 1 or self.voicing not in ("triad", "seventh"):
            raise ValueError("Choose triad or seventh and a gain in (0, 1]")
        _line(self.bars, "x.")


@dataclass(frozen=True)
class Performance:
    tempo: tuple
    modes: tuple
    voices: str | tuple[str, str]  # Moodler bank name or (lead, bass) patch identifiers
    other_pairs: tuple = ()
    effects: Effects = Effects()
    mix_level: float = 1
    gains: tuple = (0, 0)  # zero selects automatic calibration
    bars: int = 16
    variation: str = "none"
    octave_lift: bool = True
    bass_runs: bool = False
    hold: str = "none"
    dynamics: float | Swell = 1
    noise: str = "none"
    tape: bool = False
    tape_seconds: tuple = (16, 24)
    tape_feedback: tuple = (.79, .845)
    pulse_bass: bool = False
    drums: str | Groove | FramePattern | Breakbeat | Metal = "none"
    kick: str = "." * 16
    snare: str = "." * 16
    hats: str = "." * 16
    kick_fill: str = "." * 16
    snare_fill: str = "." * 16
    hat_levels: tuple = (.06, .04)
    sweep: int = 75
    roll: bool = False
    swing: int = 50
    chops: str = "." * 16
    borrow_leads: tuple = ()
    borrow_basses: tuple = ()
    pad: Pad | None = None
    kit: Kit = Kit()

    def __post_init__(self):
        if self.pad is not None and not isinstance(self.pad, Pad):
            raise ValueError("Use pad=Pad(...)")
        for role, names in (("lead", self.borrow_leads), ("bass", self.borrow_basses)):
            if not isinstance(names, tuple) or len(names) > 3:
                raise ValueError(f"Give up to three borrowed {role} patches as a tuple")
            for name in names:
                if not _patch_name(name, role):
                    raise ValueError(f"Invalid borrowed {role} patch {name!r}")
            if len(set(names)) != len(names):
                raise ValueError(f"Repeated borrowed {role} patch")
        if isinstance(self.voices, str):
            if not re.fullmatch(r"[a-z][a-z0-9_]*", self.voices):
                raise ValueError("Invalid bank name")
        elif (not isinstance(self.voices, tuple) or len(self.voices) != 2 or
              any(not _patch_name(name, part)
                  for part, name in zip(("lead", "bass"), self.voices))):
            raise ValueError("Expected (lead, bass) patch identifiers")
        if self.other_pairs:
            if isinstance(self.voices, str) or len(self.other_pairs) != 2:
                raise ValueError("Supply a fixed pair and two alternatives")
            for pair in self.other_pairs:
                if not isinstance(pair, tuple):
                    raise ValueError("Expected a lead and bass pair")
                Performance(self.tempo, self.modes, pair)
        if not 0 < self.mix_level <= 1:
            raise ValueError("Mix level must be positive and at most 1")
        low, high = self.tempo
        if not all(type(n) is int for n in self.tempo) or not 60 <= low <= high <= 255:
            raise ValueError("Expected an inclusive BPM range from 60 to 255")
        if len(self.modes) != 3 or set(self.modes) - set(MODES):
            raise ValueError("Choose three modes, repeats allowed")
        if type(self.bars) is not int or self.bars not in (1, 2, 4, 8, 16, 32):
            raise ValueError("Phrase length must be a power of two up to 32 bars")
        if not isinstance(self.kit, Kit):
            raise ValueError("Use kit=Kit(...)")
        if isinstance(self.drums, FramePattern):
            allowed = {"centre", "rim"}
        elif isinstance(self.drums, Metal):
            allowed = {"kick", "snare", "hat", "steel"}
        elif self.drums == "pattern" or isinstance(self.drums, (Groove, Breakbeat)):
            allowed = {"kick", "snare", "hat"}
        else:
            allowed = set()
        for name, path in vars(self.kit).items():
            if path and name not in allowed:
                raise ValueError(f"The selected drum pattern has no {name} part")
        if not isinstance(self.drums, (Groove, FramePattern, Breakbeat, Metal)) and self.drums not in DRUMS:
            raise ValueError("Unknown drum part")
        if not isinstance(self.dynamics, Swell) and not (
                type(self.dynamics) in (int, float) and 0 <= self.dynamics <= 4):
            raise ValueError("Use a gain from 0..4 or a Swell")
        for field, choices in ((self.noise, NOISE),
                               (self.hold, HOLD),
                               (self.variation, VARIATIONS)):
            if field not in choices:
                raise ValueError(f"Unknown setting {field!r}, choose from {choices}")
        if type(self.swing) is not int or type(self.sweep) is not int or not 25 <= self.swing <= 75 or not 1 <= self.sweep <= 255:
            raise ValueError("Invalid swing or kick sweep")
        for pair in (self.hat_levels, self.gains):
            if len(pair) != 2 or not all(0 <= x <= 1 for x in pair):
                raise ValueError("Expected two levels from 0 to 1")
        for part in (self.kick, self.snare, self.hats, self.kick_fill, self.snare_fill):
            if len(part) != 16 or set(part) - set("x."):
                raise ValueError("Drum lines need sixteen x or . steps")
            if "x" in part and self.drums != "pattern":
                raise ValueError("Written drum lines require drums='pattern'")
        if len(self.chops) != 16 or self.chops[0] != "." or set(self.chops) - set(".frt"):
            raise ValueError("Use . for capture at step zero, then . f r or t")
        if (not isinstance(self.tape_seconds, tuple) or len(self.tape_seconds) != 2
                or not all(type(v) in (int, float) for v in self.tape_seconds)
                or not 0.1 <= self.tape_seconds[0] <= self.tape_seconds[1] <= 24):
            raise ValueError("Use a tape length range in seconds from 0.1 to 24")
        if (not isinstance(self.tape_feedback, tuple) or len(self.tape_feedback) != 2
                or not all(type(v) in (int, float) for v in self.tape_feedback)
                or not 0 <= self.tape_feedback[0] <= self.tape_feedback[1] <= .95):
            raise ValueError("Use a tape feedback range from 0 to .95")
        if self.noise == "wash" and self.effects.echo:
            raise ValueError("Wash and echo share a delay buffer")
        if self.tape and self.effects != Effects():
            raise ValueError("Tape supplies its own effects rack")
        if "." * 16 != self.chops and (self.effects.echo or self.tape):
            raise ValueError("Chops share memory with tape and echo")
