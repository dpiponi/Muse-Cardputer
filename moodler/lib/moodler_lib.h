#include <math.h>
#include "band_limited.h"

typedef float sample;

// 0.1 "V"/Octave
static inline float signal_to_frequency(float x) {
    return 261.625565f*powf(2.0f, 10.0f*x);
}

static inline float frequency_to_signal(float x) {
    return 0.1f*logf(x/261.625565f)/logf(2.0f);
}

static inline float square_wave(float pulse_width, float x) {
    float i;
    return modff(x*(1.0f/(2*3.14159265358979323846f)), &i) < pulse_width ? 1.0f : -1.0f;
}

static inline float triangle_wave(float x) {
    float i;
    float phase = modff(x*(1.0f/(2*3.14159265358979323846f)), &i);
    return 2.0f*(phase < 0.5f ? phase : 1.0f-phase)-1.0f;
}

static inline float asymmetric_triangle_wave(float rise_width, float x) {
    float i;
    float phase = modff(x*(1.0f/(2*3.14159265358979323846f)), &i);
    return 2.0f*(phase < rise_width ? phase/rise_width : (1.0f-phase)/(1.0f-rise_width))-1.0f;
}

static inline float saw_wave(float x) {
    float i;
    return 2.0f*modff(x*(1.0f/(2*3.14159265358979323846f)), &i)-1.0f;
}

static inline float max(float x, float y) {
    return x > y ? x : y;
}

static inline float min(float x, float y) {
    return x < y ? x : y;
}

static inline float clamp(float a, float b, float x) {
    return x < a ? a : (x > b ? b : x);
}

static inline float Interpolate(float x, float y, float f) {
    return (1-f)*x+f*y;
}

static inline float reflect_above(float level, float x) {
    return x < level ? x : 2*level-x;
}

static inline float reflect_below(float level, float x) {
    return x > level ? x : 2*level-x;
}

static inline float noise1(int x0) {
    int x = (x0<<13) ^ x0;
    float r = ( 1.0f - ( (x * (x * x * 15731 + 789221) + 1376312589) & 0x7fffffff) / 1073741824.0f);    
    return r;
}

static inline float SmoothedNoise1(float x) {
    return noise1(x)/2  +  noise1(x-1)/4  +  noise1(x+1)/4;
}


static inline float noise(float x) {
  int integer_X    = floorf(x);
  float fractional_X = x - integer_X;

  float v1 = SmoothedNoise1(integer_X);
  float v2 = SmoothedNoise1(integer_X + 1);

  return Interpolate(v1 , v2 , fractional_X);
}


static inline void fast_sho(float x[3][3], float k, float f, float t) {
    float v00 = f * t;
    float v01 = sinf(v00);
    float v02 = cosf(v00);
    float v03 = 4 + k*k;
    float v04 = k * v01;
    float v05 = expf(-(k * v00)/2.f); // XXX <-- get rid of other exp
    float v06 = (v01 * v05)/f;

float z[3][3] = {
{1,0,0},
{((4 * expf((k * v00)/2.f) - 4 * v02 - 2 * v04) * v05)/(f*f * v03),((2 * v02 + v04) * v05)/2.f,v06},
{v06,-(f * v01 * v03 * v05)/4.f,-((-2 * v02 + v04) * v05)/2.f}
};

        for (int i = 0; i<3; ++i) {
            for (int j = 0; j < 3; ++j) {
                x[i][j] = z[i][j];
            }
        }
}

#define RELEASE 0
#define ATTACK 1
#define DECAY 2

extern sample lagrange_3rd_order_4_point[4][4];

static void upsample_lagrange_3rd_order_4_point(sample input,
                                       sample *x,
                                       sample *y) {
    x[3] = input;
    for (int i = 0; i < 4; ++i) {
        sample t = 0.0f;
        for (int j = 0; j < 4; ++j) {
            t += lagrange_3rd_order_4_point[i][j]*x[j];
        }
        y[i] = t;
    }
}

extern sample downsample_4_filter[15];

static sample downsample_4(sample *y) {
    sample t = 0.0f;
    for (int i = 0; i < 15; ++i) {
        t += downsample_4_filter[i]*y[i+1];
    }
    return t;
}

static float lerp(float x, float a, float b) {
    return (1-x)*a+x*b;
}

inline float interp(float lambda, float x, float y) {
    return (1-lambda)*x+lambda*y;
}

/*
 * Correct for positive b
 */
static inline int correct_mod(int a, int b) {
    int ret = a % b;
    return ret < 0 ? ret+b : ret;
}

static inline void sort2(float *a, float *b) {
    if (*a > *b) {
        float t = *a;
        *a = *b;
        *b = t;
    }
}

struct NodeRecord {
    const char *key;
    int value;
};

struct StateRecord {
    const char *key;
    struct NodeRecord *value1;
    int value2;
    void (*value3)(void *);
};

struct State;

int get_address(struct StateRecord *address_table, const char *node, const char *field);

void init_node(struct State *state, struct StateRecord *address_table, const char *node);

void set_cc(int m, float n);
void init_cc();
float get_cc(int m);
