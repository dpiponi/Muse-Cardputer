#pragma once
#include "drums.h"
#include "performance.h"


typedef struct { uint32_t low, high; float ring; uint16_t used; uint8_t phrase; } Steel;

/* Draw once per two bars, independently of melody and drum noise. */
static inline void steel_draw(Steel *s, unsigned count, uint32_t random) {
    unsigned all=(1u<<count)-1u;
    unsigned available=all & ~s->used;
    if(!available) {
        s->used=0;
        available=all & ~(1u<<s->phrase);
    }
    unsigned choices=0;
    for(unsigned bits=available;bits;bits&=bits-1) ++choices;
    unsigned skip=random%choices;
    while(skip--) available&=available-1;
    unsigned index=0;
    while(!(available & (1u<<index))) ++index;
    s->phrase=index;
    s->used|=1u<<index;
}

/* Split at the halfway point of each eighth, even at odd frame counts. */
static inline unsigned industrial_block(Drums *d, Steel *s, const Playback *plan,
    uint32_t seed, uint32_t tick, unsigned offset, unsigned frames) {
    const Metal *part=plan->metal;
    unsigned half=frames/2;
    if(offset==0 || offset==half) {
        const uint16_t *hits=plan->hits;
        unsigned step=(tick%8)*2+(offset!=0);
        unsigned bit=1u<<step;
        if(hits[0]&bit) {
            d->phase=0; d->kick_amp=1; d->kick_sweep=part->sweep;
        }
        if((hits[1]&bit) || (tick%(8u*part->fill_every)==8u*part->fill_every-1 && offset==half)) {
            d->snare_phase=0; d->snare_amp=(hits[1]&bit)?1.f:part->ghost;
        }
        unsigned shift=part->rotate ? (tick/8+seed)%16 : 0;
        unsigned strikes=hits[2];
        float strength=1.f;
        if(plan->steel_count) {
            if(tick%16==0 && !offset) {
                uint32_t r=seed+0x9e3779b9u*(1+tick/16);
                r=(r^(r>>16))*0x7feb352du;
                r=(r^(r>>15))*0x846ca68bu;
                steel_draw(s,plan->steel_count,r^(r>>16));
            }
            const SteelPhrase *phrase=plan->steel_phrases+s->phrase;
            unsigned bar=(tick/8)%2;
            strikes=phrase->attacks[bar];
            if(!(phrase->accents[bar] & (1u<<((step+shift)%16)))) strength=part->tap;
        }
        if(strikes & (1u<<((step+shift)%16))) {
            s->low=s->high=0;
            s->ring=part->level*strength;
            d->hat_amp=part->hat*strength;
        }
    }
    return offset<half?half:frames;
}

static inline float industrial_sample(Drums *d,Steel *s,const Metal *part) {
    /* Two inharmonic square waves ring-modulated into a short metal hit. */
    float hit=0;
    if(s->ring>.0001f) {
        s->low+=part->phase_step;
        s->high+=128300000u;
        hit=((s->low^s->high)>>31)?s->ring:-s->ring;
        s->ring*=part->decay;
    }
    return part->mix*drums_sample(d)+hit;
}
