#pragma once
#include <stdint.h>
#include "performance.h"

/* A long-short pair still occupies exactly one quarter note. */
static inline unsigned folk_frames(unsigned bpm,const FramePattern *part,unsigned tick) {
    unsigned eighth=1440000u/bpm;
    unsigned long_note=(unsigned)(eighth*part->lilt);
    return tick%2 ? 2*eighth-long_note : long_note;
}

/* Damped membrane modes near 108 and 187 Hz, plus a short noisy attack. */
typedef struct { float a,b,c,d,skin; uint32_t noise; } FrameDrum;
static inline void frame_hit(FrameDrum *f,const FramePattern *part,unsigned tick) {
    unsigned bit=1u<<(tick%32);
    int rim=(part->rim & bit)!=0;
    if(!rim && !(part->centre & bit)) return;
    f->a=0; f->b=rim?.001f:.0042f;
    f->c=0; f->d=rim?.004f:.002f;
    f->skin=rim?.115f:.045f;
}
static inline float frame_sample(FrameDrum *f) {
    if(f->skin<1e-10f) return 0;
    float low=1.9991f*f->a-.9993f*f->b;
    float high=1.9982f*f->c-.9988f*f->d;
    f->b=f->a; f->a=low; f->d=f->c; f->c=high;
    f->noise=f->noise*1664525u+1013904223u;
    f->skin*=.9985f;
    return low+high+f->skin*((f->noise>>8)*(2.f/16777216.f)-1.f);
}
