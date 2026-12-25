#include "band_limited.h"

struct Sin {
    struct BandLimited limited;
    float result;
    float phase;
    float last_sync;
};

void init_sin(struct Sin *state);
float step_sin(struct Sin *state, float dt, float frequency, float sync);
