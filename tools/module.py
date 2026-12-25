"""Create or check a trusted native Moodler module in moodler/modules."""
import argparse
import keyword
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from moodler.moodler import Error, compile_patch, read_template


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="module name without .msl")
    parser.add_argument("--new", action="store_true", help="copy an editable one-pole filter")
    args = parser.parse_args()
    name = args.name
    if (not re.fullmatch("[a-z][a-z0-9_]*", name) or keyword.iskeyword(name)
            or name in ("knob", "control", "title", "output", "transpose")):
        parser.error("Choose a module name such as warm_filter")
    path = ROOT / "moodler/modules" / (name + ".msl")
    try:
        if args.new:
            template = path.with_name("one_pole.msl").read_text()
            with path.open("x") as target:
                target.write(template)
            print(path)
            return
        spec = read_template(name)
        ports = [key + ('="a"' if kind == "const char *" else "=0")
                 for key, kind in spec["input_types"].items()]
        node = f"voice = {name}({', '.join(ports)})"
        output = "voice" if len(spec["outputs"]) == 1 else "voice." + spec["outputs"][0]
        code, _ = compile_patch(f"{node}\noutput({output})")
        subprocess.run(["cc", "-std=gnu11", "-fsyntax-only", "-I", ROOT / "moodler/lib",
                        "-x", "c", "-"], input=code, text=True, check=True)
        print(path)
        print(node)
        print(f"output({output})")
    except (Error, ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.error(f"{path}: {exc}")


if __name__ == "__main__":
    main()
