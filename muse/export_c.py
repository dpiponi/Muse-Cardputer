"""Export a music model as compact read-only C99 event tables."""
import re
from itertools import accumulate


def _cuts(weights):
    # Leave at least one 32-bit draw for every outcome, even very rare starts.
    last = 0
    for i, p in enumerate(accumulate(weights), 1):
        if i == len(weights):
            break
        last = min(2**32-len(weights)+i, max(last+1, round(p*2**32)))
        yield last


def _table(name, values, bits):
    items = list(map(str, values)) or ["0"]
    lines = [", ".join(items[i:i+12]) for i in range(0, len(items), 12)]
    return f"static const uint{bits}_t {name}[] = {{\n    "+",\n    ".join(lines)+"\n};"


def export_header(model, name):
    if not re.fullmatch("[A-Za-z][A-Za-z0-9_]*", name) or "__" in name or name.endswith("_"):
        raise ValueError("Expected a C identifier prefix")
    if model.transition_count > 65535:
        raise ValueError("Too many edges for 16-bit offsets")
    if not all(isinstance(x, int) and 0 <= x < 128 for x in model.events):
        raise ValueError("C export requires integer events from 0 to 127")
    offsets = accumulate(map(len, model.transitions), initial=0)
    dst = [j for row in model.transitions for j, _ in row]
    cuts = [c for row in model.transitions for c in _cuts([p for _, p in row])]
    return f'''/* Muse: continuous unconditioned music-event stream. */
#ifndef MUSE_{name}_H
#define MUSE_{name}_H
#include <stdint.h>
typedef struct {{ uint32_t state, rng; }} {name}_stream;

static inline uint32_t {name}_random({name}_stream *s) {{
    uint32_t x = (s->rng += UINT32_C(0x9e3779b9));
    x = (x ^ (x >> 16)) * UINT32_C(0x7feb352d);
    x = (x ^ (x >> 15)) * UINT32_C(0x846ca68b);
    return x ^ (x >> 16);
}}

static inline void {name}_init({name}_stream *s, uint32_t seed) {{
    {_table("initial", _cuts(model.starting_weights), 32)}
    s->rng = seed;
    uint32_t r = {name}_random(s), lo = 0, hi = {model.state_count-1};
    while (lo < hi) {{
        uint32_t mid = lo + (hi-lo)/2;
        if (r < initial[mid]) hi = mid;
        else lo = mid+1;
    }}
    s->state = lo;
}}

static inline uint8_t {name}_next({name}_stream *s) {{
    {_table("event", model.events, 8)}
    {_table("offset", offsets, 16)}
    {_table("dst", dst, 16)}
    {_table("cut", cuts, 32)}
    uint32_t i = s->state, e = offset[i], last = offset[i+1]-1;
    if (e < last) {{
        uint32_t r = {name}_random(s);
        /* One implicit final threshold per preceding row. */
        while (e < last && r >= cut[e-i]) ++e;
    }}
    s->state = dst[e];
    return event[i];
}}
#endif
'''
