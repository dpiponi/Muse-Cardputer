#ifndef MUSE_DRUMS_H
#define MUSE_DRUMS_H
#include <stdint.h>
#include "performance.h"
typedef struct { float phase, kick_amp, kick_sweep, hat_amp, last_noise, snare_amp, snare_phase; uint32_t rng; } Drums;
void drums_init(Drums *,uint32_t seed);
void drums_tick(Drums *,const Groove *,uint32_t tick);
float drums_sample(Drums *);
float drums_duck(const Drums *);
#endif
