"""An endless canon. Use --bridge to schedule cadences."""
from itertools import islice
from .canon import SCALE, main, player


def walk(seed=None, arrivals=(), scale=SCALE):
    stream = player(seed, arrivals, scale)
    return islice(stream, arrivals[-1]+1) if arrivals else stream


if __name__ == "__main__":
    main("perpetual")
