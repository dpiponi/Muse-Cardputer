#include <assert.h>
#include "generated/guitar_lead_0.c"

static float samples[10000];

static double error(int lag) {
    double sum = 0;
    for (int i = 1000; i < 9000; ++i) {
        double difference = samples[i] - samples[i+lag];
        sum += difference * difference;
    }
    return sum;
}

int main(void) {
    for (int note = 40; note <= 84; ++note) {
        struct mod_karplus_strong string;
        init_karplus_strong(&string);
        float pitch = (note-60)/120.f;
        for (int i = 0; i < 10000; ++i) {
            run_karplus_strong(&string, pitch, 1, .5f, .22f);
            samples[i] = string.result;
        }
        // Interpolate the minimum near one period to sub-sample precision.
        double period = 48000 / (440 * exp2((note-69)/12.0));
        int best = (int)(period*.95);
        for (int lag = best+1; lag < period*1.05; ++lag)
            if (error(lag) < error(best)) best = lag;
        double a = error(best-1), b = error(best), c = error(best+1);
        double measured = best + .5*(a-c)/(a-2*b+c);
        assert(fabs(1200*log2(measured/period)) < 5);
        for (int i = 0; i < 16000; ++i) {
            run_karplus_strong(&string, pitch, 0, .5f, .22f);
            if (i >= 15000) assert(fabsf(string.result) < .001f);
        }
    }
    puts("Guitar tuning and damping passed");
}
