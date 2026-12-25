"""Render the actual Cardputer mix on a Mac after preparing tables and patches."""
import argparse
from pathlib import Path
import subprocess
import tempfile
import wave

HERE = Path(__file__).resolve().parent


def render(here, genre, variant, bars, outputs):
    """Compile the shared C player once for a sequence of (seed, path) pairs."""
    src = here / "src"
    includes = ["-I", here.parent / "compact_c/build", "-I", here.parents[1] / "moodler/lib"]
    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp) / "mix"
        files = sorted(src.glob("*.c")) + sorted((src / "instruments").glob("*.c"))
        subprocess.run(["cc", "-O2", *includes, *files, here / "render.cpp", "-lm", "-o", binary], cwd=tmp, check=True)
        for seed, path in outputs:
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryFile() as pcm:
                subprocess.run([binary, str(genre), str(variant), str(seed),
                                str(bars)], stdout=pcm, check=True)
                pcm.seek(0)
                with wave.open(str(path), "wb") as wav:
                    wav.setparams((1, 2, 48000, 0, "NONE", ""))
                    while block := pcm.read(65536):
                        wav.writeframesraw(block)
            print(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("genre", type=int)
    parser.add_argument("variant", type=int, choices=range(3))
    parser.add_argument("seeds", type=int, nargs="+")
    parser.add_argument("--bars", type=int, default=16)
    args = parser.parse_args()
    if not 1 <= args.bars <= 512 or any(not 0 <= s < 2**32 for s in args.seeds):
        parser.error("Expected 1–512 bars and unsigned 32-bit seeds")
    outputs = [(s, HERE / "renders" / f"mix-{args.genre}-{args.variant}-{s}.wav")
               for s in args.seeds]
    render(HERE, args.genre, args.variant, args.bars, outputs)


if __name__ == "__main__":
    main()
