#include "band_limited.h"

struct Square {
    float started;
    struct BandLimited limited;
    float this_sample;
    float output_time;
    float last_output_time;
    float y;
    float result;
    float last_sync;
};

void init_square(struct Square *state);
float step_square(struct Square *state, float dt, float frequency, float pwm, float sync);
