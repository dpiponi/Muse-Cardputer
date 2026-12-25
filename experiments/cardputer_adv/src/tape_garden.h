#pragma once
#include "../../compact_c/music.h"

/* Fade the electric attack in like a guitar volume pedal. Keep pitch
   fixed during release, including whole bars with no new input. */
typedef struct { uint8_t note, pedal; unsigned age; float gain; } Garden;
static inline void garden_tick(Garden *g, MusicEvent *e) {
    if(e->melody_on) { g->note=e->melody; g->age=0; }
    if(e->bass_on) g->pedal=e->bass;
    e->melody=g->note;
    e->bass=g->pedal;
    e->melody_on=g->age<3;
    e->bass_on=1;
    if(g->age<5) ++g->age;
}
static inline float garden_swell(Garden *g,float input) {
    float target=g->age<=2?1.f:0.f;
    g->gain+=(target-g->gain)*.00006f;
    return input*g->gain;
}
