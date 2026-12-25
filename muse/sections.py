from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Melody:
    """Read positions in the seed's eight-note theme, then transform pitch."""
    order: tuple = tuple(range(8))
    direction: int = 1
    offset: int = 0
    rotate: int = 0
    descend: int = 0

    def __post_init__(self):
        if (not isinstance(self.order, tuple) or not 1 <= len(self.order) <= 8
                or any(type(i) is not int or not 0 <= i < 8 for i in self.order)):
            raise ValueError("Use one to eight theme indices in 0..7")
        if (self.direction not in (-1, 1) or type(self.direction) is not int
                or type(self.offset) is not int or not -32 <= self.offset <= 32
                or type(self.rotate) is not int or not 0 <= self.rotate <= 7
                or type(self.descend) is not int or not 0 <= self.descend <= 32):
            raise ValueError("Invalid theme transformation")


theme = Melody()


def fragment(line, length):
    if type(length) is not int or not 1 <= length <= len(line.order):
        raise ValueError("A fragment needs 1..8 notes")
    return replace(line, order=line.order[:length])


def invert(line, pivot=2):
    return replace(line, direction=-line.direction, offset=2*pivot-line.offset)


def transpose(line, steps):
    return replace(line, offset=line.offset+steps)


def reverse(line):
    return replace(line, order=line.order[::-1])


roots_only = "roots"
octave_pulse = "normal"
double_time = "double"
full_kit = "full"
kick_only = "kick"


@dataclass(frozen=True)
class Section:
    name: str = "Section"
    bars: int = 8
    melody: Melody = theme
    bass: str = octave_pulse
    drums: str = full_kit
    distortion: float = 1
    keep: str = "xxxxxxxx"
    add: str = "........"
    shift: int = 0
    attacks: int = 8
    build: bool = False
    picking: str = ""

    def __post_init__(self):
        if (not isinstance(self.name, str) or not self.name or len(self.name)>32
                or not self.name.isascii() or not self.name.isprintable()):
            raise ValueError("Give each section a short printable name")
        for n, low, high in ((self.bars,1,255), (self.shift,0,7), (self.attacks,1,8)):
            if type(n) is not int or not low <= n <= high:
                raise ValueError("Use 1..255 bars, 0..7 shift and 1..8 attacks")
        if self.picking != "" and (not isinstance(self.picking, str) or
                len(self.picking) != 8 or set(self.picking) - set("xmgts6.")):
            raise ValueError("Write eight picking steps using x m g t s 6 .")
        if not isinstance(self.melody, Melody) or type(self.build) is not bool:
            raise ValueError("Use a theme transformation and a boolean build flag")
        for line in (self.keep, self.add):
            if not isinstance(line, str) or len(line) != 8 or set(line)-set("x."):
                raise ValueError("Keep and add need eight x or . steps")
        if self.bass not in (octave_pulse, roots_only, double_time, "off"):
            raise ValueError("Use normal, roots, double or off for bass")
        if self.drums not in (full_kit, kick_only, "off"):
            raise ValueError("Use full, kick or off for drums")
        if type(self.distortion) not in (float,int) or not 1 <= self.distortion <= 8:
            raise ValueError("Lead distortion must be in 1..8")


# The original letter notation is shorthand for ordinary sections.
LETTERS = {
    "A": Section("Theme"),
    "B": Section("Answer", melody=invert(reverse(theme)), shift=1),
    "C": Section("Build", build=True),
    "D": Section("Break", keep=".x...x..", bass=roots_only),
    "F": Section("Fragment", melody=Melody((0,1,2,0,1,2,0,1)), attacks=2),
    "L": Section("Lift", melody=Melody((2,3,4,5,6,7,0,1), offset=2), add="..x...x."),
    "R": Section("Rotate", melody=Melody(rotate=1)),
    "V": Section("Inversion", melody=replace(invert(theme), descend=4)),
}
