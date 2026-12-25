#include "instruments.h"
/* Independent, deterministic selection and control variation. */
static uint32_t mix(uint32_t x) { x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;return x^(x>>16); }
static uint32_t next(uint32_t *s) { *s=*s*1664525u+1013904223u; return *s; }
Instruments instruments_select(uint8_t genre,uint32_t seed) {
 if(genre>=instrument_pool_count)genre=0;
 const InstrumentPool *pool=&instrument_pools[genre];
 Instruments chosen={&pool->leads[mix(seed^0x51514647u^genre)%pool->lead_count],
                     &pool->basses[mix(seed^0xa17c9e31u^genre)%pool->bass_count]};
 return chosen;
}
/* Keep the original arrangement on two seeds in five. Use a separate
   seed stream so the score and the unchanged voice keep their settings. */
const VoiceRef *instrument_swap(const Borrowing *choices,uint32_t seed) {
 if(!choices->count || mix(seed^0x5b17c2e1u)%5<2) return NULL;
 return &choices->options[mix(seed^0x81d904abu)%choices->count];
}

void instrument_knobs(const Instrument *voice,uint32_t *state,float *values) {
 for(unsigned i=0;i<voice->count;i++) {
  const ControlRange *r=&voice->controls[i];
  float u=(next(state)>>8)*(1.0f/16777216.0f);
  values[i]=r->minimum+u*(r->maximum-r->minimum);
 }
}
void instruments_seed_controls(const Instruments *p,uint32_t seed,float *lead,float *bass) {
 uint32_t state=seed^0x7182b9a5u;
 instrument_knobs(p->lead,&state,lead);
 instrument_knobs(p->bass,&state,bass);
}
