#pragma once
#include <math.h>
#include "drums.h"
#include "effects.h"

/* Schedule subdivisions against sample offsets, independent of block size. */
static inline unsigned pattern_block(Drums *d,const Beat *beat_plan,uint32_t seed,
    uint32_t tick,unsigned offset,unsigned frames) {
    unsigned beat=tick%8;
    unsigned fill=((tick/8+seed)%4==3);
    unsigned split=frames*beat_plan->swing/100;
    int roll=beat_plan->roll && beat==7 && ((tick/8+seed)%2);
    if(roll) split=frames/3;
    unsigned end=offset<split?split:frames;
    if(roll && offset>=split && offset<2*split) end=2*split;
    if(offset && offset!=split && !(roll && offset==2*split)) return end;
    unsigned step=2*beat+(offset!=0);
    unsigned bit=1u<<step;
    int kick=(beat_plan->kick | (fill?beat_plan->kick_fill:0)) & bit;
    int snare=(beat_plan->snare | (fill?beat_plan->snare_fill:0)) & bit;
    if(roll || (beat_plan->hats & bit))
        d->hat_amp=offset?beat_plan->upbeat:beat_plan->downbeat;
    if(kick) { d->phase=0; d->kick_amp=.94f; d->kick_sweep=beat_plan->sweep; }
    if(snare) { d->snare_amp=.9f; d->snare_phase=0; }
    return end;
}

/* Cuttings borrows the inactive echo buffer. Capture one eighth every
   two bars, then replay short forward and reversed fragments with fades. */
static inline float sample_chops(Effects *fx,const char *pattern,float input,uint32_t tick,unsigned offset,unsigned frames) {
    unsigned pos=tick%16;
    if(!fx->enabled || frames>ECHO_BUFFER) return input;
    if(pos==0) {
        fx->echo[offset]=(int16_t)(fmaxf(-1.f,fminf(1.f,input))*32767.f);
        return input;
    }
    if(pattern[pos]=='.') return input;
    unsigned size=pattern[pos]=='t'?frames/3:frames;
    unsigned index=offset%size;
    unsigned edge=index<size-1-index?index:size-1-index;
    float fade=edge<160?edge/160.f:1.f;
    if(pattern[pos]=='r') index=frames-1-index;
    return input*.47f+fade*fx->echo[index]*(.85f/32768.f);
}
