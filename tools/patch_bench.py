"""Prepare two independent dry patches for the Cardputer bench environment."""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from moodler import compile_patch

def prepare(path, label):
    code, meta = compile_patch(path.read_text())
    code = code.replace("const float dt =", "static const float dt =")
    code = code.replace("patch_init(", "static_init(").replace("patch_render(", "static_render(")
    code = code.replace("void static_", "static void static_")
    defaults = ", ".join(str(k["default"]) for k in meta["controls"]) or "0"
    code += f"""
void bench_{label}_init(void) {{ static_init(); }}
void bench_{label}_block(float *out) {{
    static const float controls[] = {{ {defaults} }};
    static_render(-5.f / 120.f, 1.f, controls, out, 256);
}}
"""
    (ROOT / f"experiments/cardputer_adv/generated/bench_{label}.inc").write_text(code)
    print(label, path)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("patches", nargs="*", type=Path, help="Two .mood files in A, B order")
    args = parser.parse_args()
    paths = args.patches or [ROOT / "examples/starter" / name for name in ("choir.mood", "lf_choir.mood")]
    if len(paths) != 2:
        parser.error("Supply exactly two patches or omit both for the choir comparison")
    for label, path in zip(("a", "b"), paths):
        prepare(path, label)
