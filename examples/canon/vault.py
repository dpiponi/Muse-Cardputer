"""Minor-mode canon with organ, bells and drums."""
from .canon import main

MINOR = (62, 64, 65, 67, 69, 70, 72, 74, 76)
CADENCES = (16, 48, 92)

if __name__ == "__main__":
    main("vault", MINOR, CADENCES)
