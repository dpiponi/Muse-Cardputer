"""Collect just the generated C player and its dependencies for a Mac build."""
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
CARD = ROOT / "experiments/cardputer_adv"
MAC = ROOT / "experiments/macos"
COMPACT = ROOT / "experiments/compact_c"
LIB = ROOT / "moodler/lib"
OUT = ROOT / "build/macos"


def export_engine(destination, extras=()):
    destination.mkdir(parents=True, exist_ok=True)
    src = CARD / "src"
    files = [*extras, COMPACT / "music.c", COMPACT / "music.h",
             CARD / "generated/balance.h", *src.glob("*.h"),
             *LIB.glob("*.c"), *LIB.glob("*.h"), *sorted((COMPACT / "build").glob("*.h"))]
    files.extend(src / name for name in ("effects.c", "drums.c", "parameters.c", "instruments_table.c"))
    # Patches use private static symbols. Compile each as its own translation unit.
    files.extend(CARD / "generated" / f.name for f in sorted((src / "instruments").glob("*.c")))
    names = set()
    for path in files:
        if path.name in names:
            raise ValueError(f"Duplicate source name {path.name}")
        names.add(path.name)
        text = re.sub(r'(?m)^(#include ")(?:[^"\n]+/)([^/"]+")', r'\1\2', path.read_text())
        (destination / path.name).write_text(text)
    shutil.copyfile(ROOT / "MOODLER-LICENSE.txt", destination / "MOODLER-LICENSE.txt")
    return names


def main():
    names = export_engine(OUT, [MAC / "main.c", MAC / "midi.c"])
    shutil.copyfile(MAC / "README.md", OUT / "README.md")
    sources = " ".join(sorted(n for n in names if n.endswith(".c")))
    (OUT / "Makefile").write_text(f"""SOURCES = {sources}

muse: $(SOURCES) $(wildcard *.h) Makefile
\t@$(CC) -std=gnu11 -O2 $(SOURCES) -framework AudioToolbox -framework CoreFoundation -o $@
""")
    print(f"Mac C project written to {OUT}")


if __name__ == "__main__":
    main()
