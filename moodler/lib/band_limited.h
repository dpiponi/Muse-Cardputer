#if !defined(BAND_LIMITED_H)
#define BAND_LIMITED_H

extern float ctable0[258];
extern float ctable1[258];
extern float cwtable0[16][258];
extern float cwtable1[16][258];

struct BandLimited {
    float data[64];
    int ptr;
};

static inline void init_band_limited(struct BandLimited *limited) {
    for (int i = 0; i < 64; ++i) {
        limited->data[i] = 0;
    }
    limited->ptr = 0;
}

static inline void add_sample(struct BandLimited *limited, float x) {
    limited->data[limited->ptr] += x;
}

static inline float get_sample(struct BandLimited *limited) {
    int ioffset = (limited->ptr-32) & 63;
    float x = limited->data[ioffset];
    limited->data[ioffset] = 0.0f;
    limited->ptr = (limited->ptr+1) & 63;
    return x;
}

extern void add_discontinuity0(struct BandLimited *limited,
                        float offset, float x);
extern void add_discontinuity1(struct BandLimited *limited, float offset, float x);
extern void add_discontinuity0w(struct BandLimited *limited, float offset,
                         float omega, float x);
extern void add_discontinuity1w(struct BandLimited *limited, float offset,
                         float omega, float x);


#endif
