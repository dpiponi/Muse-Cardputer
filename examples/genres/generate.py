#!/usr/bin/env python3
"""Generate a genre sketch using shared Muse and Moodler components."""
import argparse, math, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parents[1]
sys.path.insert(0,str(PROJECT))
from examples.genres.styles import STYLES
from examples.goth import goth
from examples.synthwave import synthwave
from preview.render import generate

def original_style(name):
    styles = {"goth": (goth, 90), "synthwave": (synthwave, 110)}
    style, bpm = styles[name]
    return style, ROOT.parent / name / "instruments", bpm

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("genre",choices=(*STYLES,"synthwave","goth"))
    p.add_argument("--seed",type=int,default=47)
    p.add_argument("--bars",type=int,default=8)
    p.add_argument("--bpm",type=float)
    p.add_argument("-o","--output",type=Path)
    p.add_argument("--score",type=Path)
    a=p.parse_args()
    if a.genre in STYLES:
        style=STYLES[a.genre]; instruments=ROOT/"instruments"/style.bank; default_bpm=style.bpm
    else:
        style,instruments,default_bpm=original_style(a.genre)
    bpm=a.bpm if a.bpm is not None else default_bpm
    if not 1<=a.bars<=64 or not math.isfinite(bpm) or not 60<=bpm<=180: p.error("bars must be 1–64 and bpm must be 60–180")
    out=a.output or ROOT/"renders"/(a.genre+"-v2.wav")
    generate(a.seed,a.bars,bpm,out,a.score or out.with_suffix(".json"),style,instruments)
if __name__=="__main__": main()
