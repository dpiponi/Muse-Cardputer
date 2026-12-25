#pragma once
#include <algorithm>
extern "C" {
void bench_a_init(void);
void bench_b_init(void);
void bench_a_block(float *);
void bench_b_block(float *);
}

static const unsigned trials=240;
static uint32_t timings[2][trials];

static void runPatchBench() {
    // Reuse player scratch space before startScore. No speaker or serial I/O.
    bench_a_init();
    bench_b_init();
    for(unsigned n=0;n<8;n++) {
        bench_a_block(lead);
        bench_b_block(lead);
    }
    for(unsigned n=0;n<trials;n++) {
        for(unsigned j=0;j<2;j++) {
            unsigned side=(j+n)%2;
            auto render=side ? bench_b_block : bench_a_block;
            uint32_t begin=micros();
            render(lead);
            timings[side][n]=micros()-begin;
        }
        if(n%32==31) delay(1);
    }
}

static void reportPatchBench() {
    for(unsigned side=0;side<2;side++) {
        auto row=timings[side];
        std::sort(row,row+trials);
        uint32_t sum=0;
        for(unsigned i=0;i<trials;i++) sum+=row[i];
        Serial.printf("%c %u MHz, 256 samples, %u runs, mean %.1f us, median %u us, max %u us\n",
                      'A'+side,getCpuFrequencyMhz(),trials,sum/(float)trials,row[trials/2],row[trials-1]);
    }
}
