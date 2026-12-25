#pragma once
#include <stdint.h>

extern const int16_t lf_512[16][512];
extern const int16_t lf_256[16][256];

static inline float lf_read(const int16_t *row, int i, int j, float mix) {
    return row[i] + mix * (row[j] - row[i]);
}

static inline float lf_sample(float phase, float effort, int high) {
    int size = high ? 256 : 512;
    float p = phase * size;
    int i = (int)p, j = (i + 1) & (size - 1);
    float pos = 15.f * effort;
    int a = pos >= 15.f ? 14 : (int)pos;
    float x = lf_read(high ? lf_256[a] : lf_512[a], i, j, p-i);
    float y = lf_read(high ? lf_256[a+1] : lf_512[a+1], i, j, p-i);
    return (x + (pos-a)*(y-x)) * (1.f/30000.f);
}
