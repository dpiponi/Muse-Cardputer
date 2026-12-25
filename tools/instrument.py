"""Create a Moodler instrument or play a short phrase through its generated C."""
import argparse
from array import array
import ctypes as ct
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from moodler import Error, MAX_CONTROLS, compile_patch
from moodler.moodler import SUPPORTED, read_template


def settings(controls, changes):
    if len(controls) > MAX_CONTROLS:
        raise ValueError(f"Maximum {MAX_CONTROLS} knobs")
    values = [c["default"] for c in controls]
    for change in changes:
        label, _, raw = change.rpartition("=")
        matches = [i for i, c in enumerate(controls) if c["label"] == label]
        if len(matches) != 1:
            raise ValueError(f"Expected one knob named {label!r}")
        i = matches[0]
        values[i] = float(raw)
    for c, value in zip(controls, values):
        low, high = c["minimum"], c["maximum"]
        if not low <= value <= high:
            raise ValueError(f"{c['label']} must be between {low} and {high}")
        print(f"{c['label']} = {value}  ({low} to {high})")
    return (ct.c_float * max(1, len(values)))(*values)


def audition(code, controls, notes, hit=False, source_audio=None, *,
             hold=None, tail=None):
    def frames_for(seconds, default):
        if seconds is None:
            return default
        if not 0 <= seconds <= 30:
            raise ValueError("Audition times must be between 0 and 30 seconds")
        return round(48000 * seconds)

    held = frames_for(hold, 72*256)
    released = frames_for(tail, 160*256)
    if not held:
        raise ValueError("Hold time must be at least one sample")
    if hit and (hold is not None or tail is not None):
        raise ValueError("Drum hits use a fixed duration")
    lib = ROOT / "moodler/lib"
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "patch.c"
        binary = Path(tmp) / "patch.so"
        source.write_text(code)
        subprocess.run(["cc", "-O2", "-shared", "-fPIC", "-I", lib, source,
                        *sorted(lib.glob("*.c")), "-lm", "-o", binary], check=True)
        patch = ct.CDLL(str(binary))
        patch.patch_init.restype = patch.patch_render.restype = None
        floats = ct.POINTER(ct.c_float)
        patch.patch_render.argtypes = [ct.c_float, ct.c_float, floats, floats, ct.c_int]
        patch.patch_init()
        samples = array("f")
        block = (ct.c_float * 512)()
        if source_audio is not None:
            notes = []
            for start in range(0, len(source_audio), 256):
                chunk = source_audio[start:start+256]
                for index, sample in enumerate(chunk):
                    block[2*index] = block[2*index+1] = sample
                patch.patch_render(0, 1, controls, block, len(chunk))
                samples.extend(block[:2*len(chunk):2])
        elif hit:
            notes = [60]
        for i, note in enumerate(notes):
            if not 0 <= note <= 127:
                raise ValueError("Use MIDI notes from 0 to 127")
            segments = [(1, 256), (0, 23744)] if hit else [
                (1, held), (0, released if i == len(notes)-1 else 20*256)]
            for gate, frames in segments:
                for start in range(0, frames, 256):
                    count = min(256, frames-start)
                    patch.patch_render((note-60)/120, gate, controls, block, count)
                    samples.extend(block[:2*count:2])
        if hit:
            for i in range(1, 257):
                samples[-i] *= i / 256
    if not all(map(math.isfinite, samples)) or not any(samples):
        raise ValueError("Patch produced silence or non-finite samples")
    return samples


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("patch", nargs="?", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--new", action="store_true")
    mode.add_argument("--modules", action="store_true")
    mode.add_argument("--check", action="store_true")
    parser.add_argument("--set", action="append", default=[], metavar="Label=value")
    parser.add_argument("--through", type=Path, metavar="EFFECT.mood", help="Process this audition with a Moodler effect")
    parser.add_argument("--hit", action="store_true", help="Play one half-second drum hit")
    parser.add_argument("--hold", type=float, help="Seconds to hold each note")
    parser.add_argument("--tail", type=float, help="Seconds after the final key release")
    parser.add_argument("--notes", nargs="+", type=int, default=[60, 67, 70, 74, 72])
    parser.add_argument("-o", type=Path)
    args = parser.parse_args()
    try:
        if args.modules:
            for name in sorted(SUPPORTED):
                spec = read_template(name)
                print(f"{name}({', '.join(spec['inputs'])}) -> {', '.join(spec['outputs'])}")
            return
        if not args.patch or args.patch.suffix != ".mood":
            parser.error("Supply a .mood file")
        if args.new:
            with args.patch.open("x") as target:
                target.write((ROOT / "examples/starter/glass.mood").read_text())
            print(args.patch)
            return
        code, meta = compile_patch(args.patch.read_text())
        print(meta["title"])
        samples = audition(code, settings(meta["controls"], args.set), args.notes, args.hit, hold=args.hold, tail=args.tail)
        if args.through:
            code, meta = compile_patch(args.through.read_text(), effect=True)
            print("Through", meta["title"])
            samples = audition(code, settings(meta["controls"], []), [], source_audio=samples)
        peak = max(map(abs, samples))
        print(f"Peak {peak:.3f}")
        if args.check:
            return
        path = args.o or args.patch.with_suffix(".wav")
        if path.suffix.lower() != ".wav":
            parser.error("Output must be a .wav file")
        pcm = array("h", (round(x / peak * 26000) for x in samples))
        if sys.byteorder != "little":
            pcm.byteswap()
        with wave.open(str(path), "wb") as wav:
            wav.setparams((1, 2, 48000, 0, "NONE", "NONE"))
            wav.writeframes(pcm.tobytes())
        print(path.resolve())
    except (Error, ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
