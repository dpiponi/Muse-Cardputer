#pragma once
#include <math.h>
#include "effects.h"
#include "../../compact_c/build/interference.h"

typedef struct {
    interference_stream density;
    uint32_t rng, phase, frequency;
    float target, depth, filtered, hit, held, mix;
    unsigned counter, variant;
} NoiseLayer;

static inline void noise_init(NoiseLayer *v,unsigned variant,uint32_t seed) {
    NoiseLayer empty={0};
    *v=empty;
    interference_init(&v->density,seed^0xb27eu);
    v->density.state=INTERFERENCE_START;
    v->rng=seed^0x67891u;
    v->variant=variant;
    v->mix=1;
}

static inline void noise_tick(NoiseLayer *v,unsigned tick) {
    if(tick%8==0) v->target=interference_next(&v->density)/3.f;
    unsigned step=tick%8;
    if(v->variant==0) {
        if(step==0 || step==3 || step==6) v->hit=1;
        v->frequency=step<4?6360000u:9520000u;
    } else if(v->variant==2) {
        v->hit=(step%2==0 || tick%13==3)?1.f:.18f;
        v->frequency=13000000u+(v->rng>>8);
    }
}

/* Keep running through bypass so the score and its interference stay in sync. */
static inline float noise_sample(NoiseLayer *v,Effects *fx,float dry,int audible) {
    v->depth+=.00014f*(v->target-v->depth);
    v->mix+=.003f*((audible?1.f:0.f)-v->mix);
    v->rng=v->rng*1664525u+1013904223u;
    float white=(v->rng>>8)*(2.f/16777216.f)-1.f;
    float texture;
    v->phase+=v->frequency;
    if(v->variant==0) {
        /* A breathing low band, struck metal and a ring-modulated bell. */
        v->filtered+=(white-v->filtered)*(.012f+.075f*v->hit);
        float triangle=1.f-4.f*fabsf((v->phase>>8)/16777216.f-.5f);
        texture=.46f*v->filtered+triangle*(dry+.12f*v->hit);
        v->hit*=.99978f;
    } else if(v->variant==1) {
        /* Noise has no regular echo. Reuse its buffer for a frayed delay. */
        float old=fx->echo[fx->echo_write]/32768.f;
        v->filtered+=.23f*(old-v->filtered);
        float record=.58f*dry+.76f*v->filtered;
        fx->echo[fx->echo_write]=(int16_t)(32767.f*fmaxf(-1,fminf(1,record)));
        if(++fx->echo_write==17231) fx->echo_write=0;
        if(++v->counter>=9) {
            v->counter=0;
            v->held=(int)(40.f*(dry+old))/40.f;
        }
        texture=.7f*old+.49f*v->held+white*(.025f+.45f*fabsf(old));
    } else {
        /* Short sample holds, clipped square pulses and bursts of static. */
        if(++v->counter>=23) { v->counter=0; v->held=dry; }
        float square=(v->phase>>31)?.14f:-.14f;
        texture=.52f*v->held+v->hit*(square+.19f*white);
        v->hit*=.99936f;
    }
    float amount=v->mix*v->depth;
    return dry*(1.f-.76f*amount)+texture*amount;
}
