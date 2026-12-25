#!/usr/bin/env python3
"""Compile compact models and Moodler instruments; Python is build-time only."""
import argparse, json, subprocess, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
import muse
from moodler import compile_patch
from experiments.compact_c.rules import harmony, harmony_vamp, harmony_drive, motion, sections
from generators.noise import interference
from generators.registry import GENRES, c_header, playback_header, menu_header

def write_tables(out, groups=None, profiles=None):
    out.mkdir(parents=True, exist_ok=True)
    count = len(GENRES) if groups is None else len(groups)
    menu = menu_header() if groups is None else "static const uint8_t menuGenres[] = {0};\n"
    (out/"genre_count.h").write_text(f"#define MUSIC_GENRE_COUNT {count}\n")
    (out/"genre_menu.h").write_text(menu)
    (out/"arrangements.h").write_text(c_header(groups, profiles))
    (out/"playback.h").write_text(playback_header(groups))
    specs=(("interference",interference,(0,0)),("harmony",harmony,0),("harmony_vamp",harmony_vamp,0),("harmony_drive",harmony_drive,0),("motion",motion,3),("sections",sections,0))
    report={}
    for name,rule,initial in specs:
        model=muse.compose(rule,initial)
        header=model.export_c(name)
        if name=="interference":
            start=next(i for i,state in enumerate(model.states) if state==(1,0))
            header=header.replace("#endif\n",f"#define INTERFERENCE_START {start}u\n#endif\n")
        if name.startswith("harmony"):
            tonic=next(i for i,(state,note) in enumerate(zip(model.states,model.events)) if state==0 and note==0)
            header=header.replace("#endif\n",f"#define {name.upper()}_TONIC_STATE {tonic}u\n#endif\n")
        (out/(name+".h")).write_text(header)
        size=3*model.state_count+6*model.transition_count-2
        report[name]={"states":model.state_count,"edges":model.transition_count,"table_bytes_estimate":size}
        print(f"{name}: {model.state_count} states, {model.transition_count} edges, about {size} table bytes")
    (out/"model_sizes.json").write_text(json.dumps(report,indent=2)+"\n")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--cc",default="cc")
    args=parser.parse_args()
    out=HERE/"build"
    write_tables(out)
    libs=set()
    for name in ("lead","bass"):
        source,meta=compile_patch((ROOT/"examples/goth/instruments"/(name+".mood")).read_text())
        source=source.replace("const float dt =", "static const float dt =")
        source=source.replace("patch_init(",name+"_patch_init(").replace("patch_render(",name+"_patch_render(")
        (out/(name+".c")).write_text(source)
        libs.update(Path(x).stem+".c" for x in meta["links"])
    cmd=[args.cc,"-std=c99","-O2","-I",str(out),"-I",str(ROOT/"moodler/lib"),str(HERE/"main.c"),str(HERE/"music.c"),str(out/"lead.c"),str(out/"bass.c"),str(ROOT/"moodler/lib/moodler_lib.c"),*[str(ROOT/"moodler/lib"/x) for x in sorted(libs)],"-lm","-o",str(out/"compact_music")]
    subprocess.run(cmd,check=True)
    print("Built",out/"compact_music")
if __name__=="__main__": main()
