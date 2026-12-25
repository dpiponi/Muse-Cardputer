#include "drums.h"
#include <math.h>
void drums_init(Drums *d,uint32_t seed) {
 d->phase=0;d->kick_amp=0;d->kick_sweep=0;d->hat_amp=0;d->last_noise=0;d->snare_amp=0;d->snare_phase=0;d->rng=seed;
}
void drums_tick(Drums *d,const Groove *part,uint32_t tick) {
 unsigned bit=1u<<(tick%32);
 if(part->kick & bit) {
  d->phase=0; d->kick_amp=part->kick_level; d->kick_sweep=part->sweep;
 }
 if((part->snare | part->ghosts) & bit) {
  d->snare_phase=0;
  d->snare_amp=(part->snare & bit)?part->snare_level:part->ghost_level;
 }
 if(part->hats & bit) d->hat_amp=part->hat_level;
 else if(part->soft_hats & bit) d->hat_amp=part->soft_hat;
}
float drums_sample(Drums *d) {
 float out=0;
 if(d->kick_amp>0.0001f) {
  /* Low-cost sine approximation; kick drops toward 48 Hz. */
  float x=d->phase; float wave=1.27323954f*x-0.405284735f*x*fabsf(x);
  out=0.52f*wave*d->kick_amp;
  d->phase+=6.283185307f*(48.0f+d->kick_sweep)/48000.0f;
  if(d->phase>3.141592654f)d->phase-=6.283185307f;
  d->kick_amp*=0.99955f;d->kick_sweep*=0.9992f;
 }
 if(d->hat_amp>0.0001f || d->snare_amp>0.0001f) {
  d->rng=d->rng*1664525u+1013904223u;
  float noise=(float)(d->rng>>8)*(2.0f/16777216.0f)-1.0f;
  out+=(noise-d->last_noise)*0.5f*d->hat_amp;d->last_noise=noise;d->hat_amp*=0.997f;
  if(d->snare_amp>0.0001f) {
   float x=d->snare_phase;float tone=1.27323954f*x-0.405284735f*x*fabsf(x);
   out+=(0.24f*noise+0.14f*tone)*d->snare_amp;
   d->snare_phase+=6.283185307f*185.0f/48000.0f;
   if(d->snare_phase>3.141592654f)d->snare_phase-=6.283185307f;
   d->snare_amp*=0.9994f;
  }
 }
 return out;
}
float drums_duck(const Drums *d) { return 1.0f-0.45f*d->kick_amp; }
