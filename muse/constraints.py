"""Musical instructions compiled into a small, fixed set of player controls."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Rule:
    action: str
    subject: str
    value: object = None


def require(subject):
    return Rule("require", subject)


def prefer(subject):
    return Rule("prefer", subject)


def avoid(subject):
    return Rule("avoid", subject)


def maximum_leap(semitones):
    """Limit the distance between lead attacks within a bar."""
    if type(semitones) is not int or not 5 <= semitones <= 12:
        raise ValueError("maximum_leap needs 5 to 12 semitones")
    return Rule("require", "maximum leap", semitones)


def resolve_to(tone):
    if tone not in ("root", "third", "fifth"):
        raise ValueError("resolve to the root, third or fifth")
    return Rule("resolve", tone)


def chord(slot):
    if type(slot) is not int or not 0 <= slot <= 4:
        raise ValueError("chord needs a palette position from 0 to 4")
    return Rule("chord", "palette", slot)


def at(bar, instruction):
    if type(bar) is not int or not 1 <= bar <= 8:
        raise ValueError("choose a bar from 1 to 8")
    if not isinstance(instruction, Rule) or instruction.action not in ("resolve", "chord"):
        raise ValueError("at needs resolve_to(...) or chord(...)")
    return Rule("at", instruction.action, (bar, instruction))


@dataclass(frozen=True)
class Settings:
    leap: int = 7
    repeats: int = 0
    steps: int = 0
    all_bars: int = 0
    chord_repeats: int = 0
    fifths: int = 0


def compile_rules(melody, harmony):
    notes, chords, controls = {}, {}, {}
    for part, instructions, goals, destination in (
        ("melody", melody, notes, "resolve"),
        ("harmony", harmony, chords, "chord"),
    ):
        seen = set()
        for rule in instructions:
            if not isinstance(rule, Rule):
                raise ValueError(f"expected a {part} instruction, got {rule!r}")
            if rule.action == "at" and rule.subject == destination:
                bar, target = rule.value
                if bar in goals:
                    raise ValueError(f"duplicate {part} goal in bar {bar}")
                goals[bar] = target.subject if part == "melody" else target.value
                continue
            if rule.subject in seen:
                raise ValueError(f"conflicting {part} instructions for {rule.subject}")
            seen.add(rule.subject)
            fields = ({"stepwise motion": "steps", "repeated notes": "repeats"}
                      if part == "melody" else
                      {"descending fifths": "fifths", "repeated chords": "chord_repeats"})
            if rule.action in ("prefer", "avoid") and rule.subject in fields:
                controls[fields[rule.subject]] = 1 if rule.action == "prefer" else -1
            elif rule.action == "require" and part == "melody":
                if rule.subject == "maximum leap" and rule.value is not None:
                    controls["leap"] = rule.value
                elif rule.subject == "no repeated notes":
                    controls["repeats"] = 0
                else:
                    raise ValueError(f"unsupported melody requirement {rule.subject!r}")
            elif part == "harmony" and rule == require("no repeated chords"):
                controls["chord_repeats"] = -2
            else:
                raise ValueError(f"unsupported {part} instruction {rule!r}")
            if part == "melody":
                controls["all_bars"] = 1
        if any("no " + item in seen for item in seen):
            raise ValueError(f"conflicting repetition rules for {part}")
    return notes, chords, Settings(**controls)
