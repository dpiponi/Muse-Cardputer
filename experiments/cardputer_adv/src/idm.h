#pragma once
#include "drums.h"
#include <math.h>

/* Split an eighth at exact sample boundaries. Only the first block of
   each subdivision triggers drums. Keep the noise generator independent. */
static inline unsigned breakbeat_block(Drums *d, const Breakbeat *part, uint32_t seed,
    uint32_t tick, unsigned offset, unsigned frames, float *pitch) {
    unsigned sub=offset*4/frames;
    unsigned end=((sub+1)*frames+3)/4;
    if(part->wow || part->flutter) {
        float phase=(tick%32 + (float)offset/frames)*0.19634954f;
        *pitch+=part->wow*sinf(phase)+part->flutter*sinf(phase*13);
    }
    if(offset!=(sub*frames+3)/4) return end;
    uint32_t step=tick*4+sub, bar=tick/8;
    unsigned pos=step%32;
    uint32_t pattern=(seed ^ (bar/part->phrase_bars))*2654435761u;
    pattern ^= pattern>>16;
    float levels[3]={0};
    for(unsigned i=0;i<part->count;i++) {
        const DrumHit *hit=part->hits+i;
        if(bar%hit->every!=hit->every-1u) continue;
        unsigned source=hit->rotation==ROTATE_SEED ? seed :
                        hit->rotation==ROTATE_PHRASE ? pattern : 0;
        unsigned index=(step+source%hit->cycle)%hit->cycle;
        if(!(hit->mask & (1u<<index))) continue;
        switch(hit->condition) {
            case WHEN_STEP: if(!(pattern & (1u<<pos))) continue; break;
            case WHEN_PHRASE: if(!(pattern & 1)) continue; break;
            case WHEN_EARLY: if(pattern & 2) continue; break;
            case WHEN_LATE: if(!(pattern & 2)) continue; break;
        }
        levels[hit->drum]=hit->level+hit->ramp*(index-hit->start);
    }
    if(levels[DRUM_KICK]) {
        d->phase=0; d->kick_amp=levels[DRUM_KICK]; d->kick_sweep=part->sweep;
    }
    if(levels[DRUM_SNARE]) { d->snare_phase=0; d->snare_amp=levels[DRUM_SNARE]; }
    if(levels[DRUM_HAT]) d->hat_amp=levels[DRUM_HAT];
    return end;
}
