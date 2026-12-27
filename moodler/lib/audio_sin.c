#include <math.h>

#include "audio_sin.h"

void init_sin(struct Sin *state) {
    init_band_limited(&state->limited);
    state->phase = 0.0f;
    state->last_sync = 0.0f;
}

float step_sin(struct Sin *state, float dt, float frequency, float sync) {
    /* A free-running sine has no discontinuity to correct. Avoid the BLEP
       ring-buffer path used by hard-synced oscillators. */
    if (sync == 0.0f && state->last_sync == 0.0f) {
        float result = sinf(state->phase);
        state->phase += dt*2.0f*3.14159265358979323846f*frequency;
        if (state->phase >= 2.0f*3.14159265358979323846f)
            state->phase -= 2.0f*3.14159265358979323846f;
        state->last_sync = sync;
        return result;
    }
    float period = 1.0f/frequency;
    float sync_time;
    float normalised_f = frequency*dt;
    int sync_pending = 0;

    if (state->last_sync < 0 && sync >= 0) {
        sync_time = state->last_sync/(state->last_sync-sync);
        sync_pending = 1;
    }
    if (!sync_pending || sync_time != 0) { // Can't be zero can it?
        //printf("sin(state->phase) = %f\n", sin(state->phase));
        add_sample(&state->limited, sinf(state->phase));
    }
    if (sync_pending) {
        sync_pending = 0;
        float value_at_sync =
            sinf(state->phase+sync_time*2*3.14159265358979323846f*normalised_f);
        float gradient_at_sync =
            cosf(state->phase+sync_time*2*3.14159265358979323846f*normalised_f);
        //printf("val = %f, grad = %f, sync = %f\n", 
        //        value_at_sync, gradient_at_sync, sync_time);
        add_discontinuity0w(&state->limited,
                            sync_time,
                            2.0f*normalised_f,
                            -value_at_sync);
        add_discontinuity1w(&state->limited,
                            sync_time,
                            2.0f*normalised_f,
                            2*3.14159265358979323846f*normalised_f*(1-gradient_at_sync));
        state->phase = (-sync_time)*dt*2*3.14159265358979323846f*frequency;
    }

    float result = get_sample(&state->limited);
    //printf("x=<%f>\n", result);

    state->phase += dt*2*3.14159265358979323846f*frequency;
    if (state->phase >= 2.0f * 3.14159265358979323846f) state->phase -= 2.0f * 3.14159265358979323846f;
    if (state->phase < 0.0f) state->phase += 2.0f * 3.14159265358979323846f;

    state->last_sync = sync;

    return result;
}
