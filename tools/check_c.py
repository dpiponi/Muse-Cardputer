#!/usr/bin/env python3
"""Build and run the portable C music and Cardputer DSP checks."""
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
COMPACT = ROOT / "experiments/compact_c"
CARDPUTER = ROOT / "experiments/cardputer_adv"

def run(command):
    subprocess.run([str(x) for x in command], cwd=ROOT, check=True)

def main():
    run([sys.executable, COMPACT / "build.py"])
    run([sys.executable, CARDPUTER / "prepare_instruments.py"])
    includes = ["-I", COMPACT / "build", "-I", COMPACT]
    with tempfile.TemporaryDirectory(prefix="muse-c-checks-") as tmp:
        output = Path(tmp)
        run(["c++", "-std=c++14", CARDPUTER / "test_screen.cpp", "-o", output / "screen"])
        run([output / "screen"])
        for name in ("test_music", "test_genres", "test_modes", "test_all_modes", "test_generators", "test_songs", "test_counterpoint"):
            binary = output / name
            run(["cc", "-std=c99", "-O2", *includes, COMPACT / (name + ".c"), COMPACT / "music.c", "-o", binary])
            run([binary])
        for name in ("test_drums", "test_effects"):
            binary = output / name
            source = "drums.c" if name == "test_drums" else "effects.c"
            run(["cc", "-std=c99", "-O2", CARDPUTER / (name + ".c"), CARDPUTER / "src" / source, "-lm", "-o", binary])
            run([binary])
        binary = output / "test_tempo"
        run(["cc", "-std=c99", "-O2", *includes, CARDPUTER / "test_tempo.c", COMPACT / "music.c", CARDPUTER / "src/effects.c", "-lm", "-o", binary])
        run([binary])
        binary = output / "test_guitar"
        run(["cc", "-std=c99", "-O2", "-I", ROOT / "moodler/lib", CARDPUTER / "test_guitar.c", "-lm", "-o", binary])
        run([binary])
        binary = output / "test_instruments"
        wrappers = sorted((CARDPUTER / "src/instruments").glob("*.c"))
        support = ROOT / "moodler/lib"
        run(["cc", "-std=c99", "-O2", *includes, "-I", support, CARDPUTER / "test_instruments.c", CARDPUTER / "src/instruments_table.c", CARDPUTER / "src/parameters.c", *wrappers, *sorted(support.glob("*.c")), "-lm", "-o", binary])
        run([binary])

if __name__ == "__main__":
    main()
