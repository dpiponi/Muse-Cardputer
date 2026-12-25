#pragma once
#include <stdint.h>

extern const int16_t fm_sine[1025];

static inline float fm_lookup(uint32_t phase, float radians) {
    // Convert signed radians at 26-bit resolution, then wrap in unsigned
    // arithmetic. The caller bounds the offset well inside int32_t range.
    int32_t offset = (int32_t)(radians * 10680707.43088f);
    uint32_t p = phase + ((uint32_t)offset << 6);
    unsigned i = p >> 22;
    float mix = (p & 0x3fffffu) * (1.f / 4194304.f);
    return (fm_sine[i] + mix * (fm_sine[i+1] - fm_sine[i])) * (1.f / 32767.f);
}
