"""Write or audition a single Muse score without installing it in the menu."""
import argparse
import contextlib
import io
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from experiments.cardputer_adv import prepare_instruments, render
from experiments.compact_c import build
from moodler import MAX_CONTROLS, Error, compile_patch
from muse.arrangement import Generator
from muse.performance import Performance
from muse.song import Song, Figures

CARD = ROOT / "experiments/cardputer_adv"
STARTER = ROOT / "examples/starter/first_song.py"


def instruments():
    for path in sorted((CARD / "patches").glob("*/*.mood")):
        match = re.fullmatch(r"(lead|bass)(?:_(\d+))?", path.stem)
        if match:
            part, number = match.groups()
            name = f"{path.parent.name}_{part}_{number or '0'}"
            _, metadata = compile_patch(path.read_text())
            if len(metadata["controls"]) <= MAX_CONTROLS:
                print(f"{name:32} {metadata['title']}")


def load_score(path):
    # Use a stable module name for generated C identifiers, even for "My Song.py".
    namespace = runpy.run_path(str(path), run_name="preview_score")
    for key, expected in (("score", Generator), ("performance", Performance),
                          ("song", Song), ("figures", Figures)):
        if key not in namespace and key in ("song", "figures"):
            continue
        if not isinstance(namespace.get(key), expected):
            raise ValueError(f"Define {key} = {expected.__name__ if key != 'score' else 'generator'}(...)")
    return SimpleNamespace(**namespace)


def preview(path, bars, outputs):
    script = load_score(path)
    # The runtime has three variants per menu slot. All point to one score.
    groups = ((script,) * 3,)
    profiles = ((script.score.name, script.performance.tempo[0]),)
    with tempfile.TemporaryDirectory(prefix="muse-song-") as tmp:
        root = Path(tmp)
        compact = root / "experiments/compact_c"
        card = root / "experiments/cardputer_adv"
        src = card / "src"
        src.mkdir(parents=True)
        with contextlib.redirect_stdout(io.StringIO()):
            build.write_tables(compact / "build", groups, profiles)
            shutil.copytree(ROOT / "moodler/lib", root / "moodler/lib")
            shutil.copy2(CARD / "measure_levels.c", card)
            prepare_instruments.prepare(card, groups)
        print(f"{script.score.name} — score and instruments checked", flush=True)
        if not outputs:
            return
        for name in ("music.h", "music.c"):
            shutil.copy2(build.HERE / name, compact)
        for source in (CARD / "src").iterdir():
            if source.suffix in (".h", ".c") and source.name not in ("instruments_table.c", "instruments.h"):
                shutil.copy2(source, src)
        shutil.copy2(CARD / "render.cpp", card)
        render.render(card, 0, 0, bars, outputs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, nargs="?", help="a trusted Python score")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--new", action="store_true", help="write a starter score at FILE")
    action.add_argument("--voices", action="store_true", help="list patch identifiers and names")
    action.add_argument("--check", action="store_true", help="check the score and patches without a WAV")
    parser.add_argument("--seed", nargs="+", type=int, default=[47], help="one or more seeds")
    parser.add_argument("--bars", type=int, default=16)
    parser.add_argument("-o", "--output", type=Path, help="WAV path for a single seed")
    args = parser.parse_args()
    if args.voices:
        instruments()
        return
    path = args.file
    if not path or path.suffix != ".py":
        parser.error("Give a Python file, for example my_song.py")
    if args.new:
        if path.exists() or path.is_symlink():
            parser.error(f"{path} already exists")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x") as out:
            out.write(STARTER.read_text())
        print(f"Created {path}. Edit it, then run python3 tools/song.py \"{path}\"")
        return
    if not 1 <= args.bars <= 512 or any(not 0 <= s < 2**32 for s in args.seed):
        parser.error("Expected 1–512 bars and seeds from 0 to 4294967295")
    if args.output and (args.output.suffix.lower() != ".wav" or len(args.seed) != 1):
        parser.error("Use -o with one seed and a .wav filename")
    outputs = [] if args.check else [
        (s, args.output or path.with_name(f"{path.stem}-{s}.wav")) for s in args.seed]
    try:
        preview(path.resolve(), args.bars, outputs)
    except (ValueError, TypeError, AttributeError, NameError, ImportError, OSError,
            SyntaxError, IndexError, KeyError, subprocess.CalledProcessError) as exc:
        parser.error(f"{path} — {exc}")


if __name__ == "__main__":
    main()
