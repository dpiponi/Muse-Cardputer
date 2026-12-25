"""Three-part maximum-entropy canon with optional future resolutions."""
from itertools import islice
import muse

SCALE = (62, 64, 65, 67, 69, 71, 72, 74, 76)
ARRIVALS = (16, 48, 80, 108)
CONSONANT = sum(1 << k for k in (0, 3, 4, 7, 8, 9))


@muse.music_rule
def canon_step(state, scale):
    history, length = state
    a = (history >> 4) & 15
    b = history & 15
    c = choose(range(9))
    assert 0 < abs(c-b) and abs(c-b) <= 3
    assert abs(scale[c]-scale[b]) <= 5
    if abs(b-a) == 3:
        assert (c-b)*(b-a) < 0 and abs(c-b) == 1
    for delay in (4, 8):
        if length >= delay:
            echo = (history >> (4*(delay-1))) & 15
            gap = scale[c] - scale[echo] + 3*delay
            assert gap >= 3 and (CONSONANT >> (gap % 12)) & 1
            if length > delay and (gap % 12 == 0 or gap % 12 == 7):
                prior = (history >> (4*delay)) & 15
                assert gap != scale[b] - scale[prior] + 3*delay
    history = ((history << 4) | c) & 0xfffffffff
    return (history, min(length+1, 9)), scale[c]


def player(seed=None, arrivals=(), scale=SCALE):
    model = muse.compose(canon_step, (0x02, 2), scale)
    stream = model.perform(seed)

    def chord(state):
        history, _ = state
        return tuple(scale[(history >> shift) & 15] % 12 for shift in (0, 16, 32))

    targets = []
    for t in arrivals:
        # t indexes the tune from zero; require(1, ...) means next note.
        targets.append((t, lambda s: set(chord(s)) == {4, 7}))
        targets.append((t+1, lambda s: chord(s) in ((5, 9, 2), (9, 5, 2))))
    if targets:
        stream.require_all(targets)
    return stream


def main(style="canon", scale=SCALE, arrivals=ARRIVALS):
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default={"vault": 2, "perpetual": 47}.get(style))
    if style == "perpetual":
        parser.add_argument("--bridge", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--header", type=Path, help="Export an unconditioned C99 stream")
    mode.add_argument("--notes", type=int, help="Print N MIDI pitches instead of rendering")
    mode.add_argument("--wav", type=Path, help="Override output filename")
    args = parser.parse_args()
    if style == "perpetual":
        if args.bridge:
            style = "cadences"
        else:
            arrivals = ()
    if args.header:
        args.header.write_text(player(scale=scale).model.export_c())
        return
    stream = player(args.seed, arrivals, scale)
    if args.notes is not None:
        if args.notes < 0:
            parser.error("--notes must be nonnegative")
        for note in islice(stream, args.notes):
            print(note)
        return
    from .audio import render
    path = args.wav or Path(__file__).resolve().parent / "renders" / (style+".wav")
    path.parent.mkdir(parents=True, exist_ok=True)
    render(stream, arrivals, style == "vault", path)
    print(path)


if __name__ == "__main__":
    main()
