#!/usr/bin/env python3
"""Compile genre instrument pools and generate the C dispatch table."""
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from muse.performance import FramePattern
from moodler import MAX_CONTROLS, Error, compile_patch
from experiments.cardputer_adv.balance import calibrate
from generators.registry import patch_key, patch_pools, scripts


def borrowing(groups, pools):
    """Reuse calibrated slots. Standalone previews may need extra patches."""
    slots = {}
    for index, pool in enumerate(pools):
        for slot, pair in enumerate(pool):
            for side, patch in enumerate(pair):
                slots.setdefault((side, patch), (index, 3 * side + slot))

    rows = []
    missing = [[], []]
    for group in groups:
        for script in group:
            row = []
            perf = script.performance
            for side, names in enumerate((perf.borrow_leads, perf.borrow_basses)):
                for name in names:
                    key = (side, patch_key(script, name, ("lead", "bass")[side]))
                    if key not in slots:
                        offset = len(missing[side])
                        slots[key] = (len(pools) + offset // 3, 3 * side + offset % 3)
                        missing[side].append(key[1])
                    row.append(slots[key])
            rows.append(row)

    for start in range(0, max(map(len, missing)), 3):
        # Calibration uses three pairs per pool. Pad unused slots with known voices.
        sides = [voices[start:start+3] for voices in missing]
        for side, voices in enumerate(sides):
            voices.extend([pools[0][0][side]] * (3 - len(voices)))
        pools.append(list(zip(*sides)))
    if len(pools) > 256:
        raise ValueError("Too many instrument pools including borrowed voices")
    return rows


def prepare(here=HERE, groups=None):
    generated=here/"generated"; generated.mkdir(exist_ok=True)
    wrappers=here/"src/instruments"; wrappers.mkdir(parents=True,exist_ok=True)
    required=set(); declarations=[]; controls_defs=[]; pool_defs=[]; pool_entries=[]; total=0
    patches = {}
    groups = tuple(scripts() if groups is None else groups)
    pools, _ = patch_pools(groups)
    swaps = borrowing(groups, pools)
    patches_needed = {patch for pool in pools for pair in pool for patch in pair}
    kits = []
    for group in groups:
        for script in group:
            kit = []
            perf = script.performance
            # Centre and rim use the first two hit slots on frame drums.
            first = ("centre", "rim") if isinstance(perf.drums, FramePattern) else ("kick", "snare")
            for role in (*first, "hat", "steel", "effect", "pad0", "pad1", "pad2"):
                if role.startswith("pad"):
                    name = perf.pad.patch if perf.pad else ""
                elif role == "effect":
                    name = perf.effects.patch
                else:
                    name = getattr(perf.kit, role) or getattr(perf.drums, role + "_patch", "")
                key = ((Path(script.__file__).resolve().parent / name).resolve(), role) if name else None
                if key:
                    patches_needed.add(key)
                kit.append(key)
            kits.append(kit)
    active = set()
    for index, key in enumerate(sorted(patches_needed, key=str)):
        if isinstance(key, tuple):
            path, role = key
            prefix = f"local_patch_{role}_{index}"
            active.add(prefix)
        else:
            prefix = key
            name, part, number = prefix.rsplit("_", 2)
            suffix = "" if int(number) == 0 else f"_{number}"
            path = HERE/"patches"/name/f"{part}{suffix}.mood"
        if not path.is_file():
            raise ValueError(f"Unknown instrument {prefix!r}. Expected {path}")
        try:
            code, meta = compile_patch(path.read_text(), effect=isinstance(key, tuple) and role == "effect")
        except Error as exc:
            raise ValueError(f"{path}: {exc}") from exc
        code=code.replace("const float dt =", "static const float dt =")
        code=code.replace("patch_init(",prefix+"_init(").replace("patch_render(",prefix+"_render(")
        (generated/(prefix+".c")).write_text(code)
        (wrappers/(prefix+".c")).write_text(f'#include "../../generated/{prefix}.c"\n')
        declarations.append(f"void {prefix}_init(void);\nvoid {prefix}_render(float,float,const float*,float*,int);")
        controls=meta["controls"]
        if len(controls) > MAX_CONTROLS:
            raise ValueError(f"{path}: maximum {MAX_CONTROLS} knobs")
        rows=["{"+", ".join(f"{float(c[k]):.8f}f" for k in ("default","minimum","maximum"))+"}" for c in controls]
        controls_defs.append(f"static const ControlRange {prefix}_controls[] = {{"+", ".join(rows or ["{0,0,0}"])+"};")
        label=json.dumps(meta["title"],ensure_ascii=True)
        patches[key] = f"    {{{prefix}_init, {prefix}_render, {prefix}_controls, {len(controls)}, {label}}}"
        required.update(meta["links"]);total+=1
    for file in wrappers.glob("local_patch_*.c"):
        if file.stem not in active and file.read_text() == f'#include "../../generated/{file.name}"\n':
            file.unlink()
    for i, pool in enumerate(pools):
        arrays = []
        for part, voices in zip(("lead", "bass"), zip(*pool)):
            array = f"pool_{i}_{part}"
            entries = ",\n".join(patches[v] for v in voices)
            pool_defs.append(f"static const Instrument {array}[] = {{\n{entries}\n}};")
            arrays.append(array)
        pool_entries.append("    {" + ", ".join(arrays) + ", 3, 3}")
    (here/"src/instruments.h").write_text("""#ifndef MUSE_INSTRUMENTS_H
#define MUSE_INSTRUMENTS_H
#define INSTRUMENT_CONTROLS @COUNT@
#include <stddef.h>
#include <stdint.h>
typedef struct { float initial, minimum, maximum; } ControlRange;
typedef void (*PatchInit)(void);
typedef void (*PatchRender)(float,float,const float*,float*,int);
typedef struct { PatchInit init; PatchRender render; const ControlRange *controls; uint8_t count; const char *name; } Instrument;
typedef struct { const Instrument *lead, *bass; } Instruments;
typedef struct { const Instrument *leads, *basses; uint8_t lead_count, bass_count; } InstrumentPool;
typedef struct { uint8_t pool, slot; } VoiceRef;
typedef struct { uint8_t count; VoiceRef options[6]; } Borrowing;
extern const Borrowing borrowing[];
const VoiceRef *instrument_swap(const Borrowing *, uint32_t seed);
enum { HIT_SLOTS=4, EFFECT_SLOT=HIT_SLOTS, PAD_SLOT=EFFECT_SLOT+1, AUX_SLOTS=PAD_SLOT+3 };
extern const Instrument *const score_patches[][AUX_SLOTS];
extern const InstrumentPool instrument_pools[];
extern const size_t instrument_pool_count;
Instruments instruments_select(uint8_t genre, uint32_t seed);
void instrument_knobs(const Instrument *,uint32_t *,float *);
void instruments_seed_controls(const Instruments *, uint32_t, float *, float *);
#endif
""".replace("@COUNT@", str(MAX_CONTROLS)))
    table='#include "instruments.h"\n'+"\n".join(declarations)+"\n"+"\n".join(controls_defs)+"\n"+"\n".join(pool_defs)+"\nconst InstrumentPool instrument_pools[]={\n"+",\n".join(pool_entries)+"\n};\nconst size_t instrument_pool_count=sizeof(instrument_pools)/sizeof(instrument_pools[0]);\n"
    table += "const Borrowing borrowing[] = {\n"
    for row in swaps:
        refs = ", ".join(f"{{{pool},{slot}}}" for pool, slot in row) or "{0,0}"
        table += f"    {{{len(row)}, {{{refs}}}}},\n"
    table += "};\n"
    names = {}
    for kit in kits:
        for key in kit:
            if key and key not in names:
                name = f"aux_{len(names)}"
                names[key] = "&" + name
                table += f"static const Instrument {name} = {patches[key]};\n"
    table += "const Instrument *const score_patches[][AUX_SLOTS] = {\n"
    for kit in kits:
        table += "    {" + ", ".join(names.get(key, "NULL") for key in kit) + "},\n"
    table += "};\n"
    (here/"src/instruments_table.c").write_text(table)
    (generated/"links.json").write_text(json.dumps(sorted(required),indent=2)+"\n")
    calibrate(here)
    print(f"Compiled {total} Moodler patches across {len(pool_entries)} genre pools; linked modules: {', '.join(sorted(required)) or 'none'}")
if __name__=="__main__":prepare()
