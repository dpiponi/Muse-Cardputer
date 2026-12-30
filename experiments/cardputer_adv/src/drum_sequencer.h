#pragma once
#include <math.h>
#include "drums.h"

static inline void drum_phrase_levels(const DrumHit *hits, unsigned count, float levels[3],
    uint32_t seed, uint32_t step, uint32_t bar, uint32_t pattern) {
    unsigned pos=step%32;
    for(unsigned i=0;i<count;i++) {
        const DrumHit *hit=hits+i;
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
}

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
    uint32_t pattern=(seed ^ (bar/part->phrase_bars))*2654435761u;
    pattern ^= pattern>>16;
    float levels[3]={0};
    drum_phrase_levels(part->hits,part->count,levels,seed,step,bar,pattern);
    if(part->form_bars) {
        unsigned local_bar=bar%part->form_bars;
        const DrumSection *section=part->form;
        while(local_bar>=section->bars) {
            local_bar-=section->bars;
            ++section;
        }
        // Pick one phrase for the entire visit to this section.
        uint32_t choice=(seed ^ (bar-local_bar))*0x9e3779b9u;
        choice^=choice>>16;
        const DrumPhrase *phrase=&section->phrases[choice%section->count];
        drum_phrase_levels(phrase->hits,phrase->count,levels,seed,
                           local_bar*32+step%32,local_bar,pattern);
    }
    if(levels[DRUM_KICK]) {
        d->phase=0; d->kick_amp=levels[DRUM_KICK]; d->kick_sweep=part->sweep;
    }
    if(levels[DRUM_SNARE]) { d->snare_phase=0; d->snare_amp=levels[DRUM_SNARE]; }
    if(levels[DRUM_HAT]) d->hat_amp=levels[DRUM_HAT];
    return end;
}
