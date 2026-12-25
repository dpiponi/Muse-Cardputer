#!/usr/bin/env python3
"""Render the goth example with the shared Muse/Moodler engine."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1]))
from examples.goth import goth as style
from preview import render as engine

def make_score(seed, bars):
    return engine.make_score(seed, bars, style)

class Instruments(engine.Instruments):
    def __init__(self, tmp):
        super().__init__(tmp, ROOT / "instruments")

if __name__ == "__main__":
    engine.main(style, ROOT, 90, "black_velvet_generated.wav")
