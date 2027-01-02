#pragma once
#include <stdint.h>

typedef struct {
    float chorus, phaser, echo, reverb, tremolo, saturation, dotted;
    uint8_t tremolo_beats, bass_drive, slow_sweep;
    float echo_mix, reverb_mix;
    uint8_t route, order[7];
    float feedback_low, feedback_high, mix;
    uint32_t throws;
    const float *ride;
    uint8_t ride_count;
    float damping;
    uint32_t loop_min, loop_max;
    float bend_amount;
    uint8_t bend_every;
    float reverb_decay;
} EffectPlan;

typedef struct {
    uint16_t kick, snare, hats, kick_fill, snare_fill;
    float downbeat, upbeat;
    uint8_t sweep, roll, swing;
} Beat;

typedef struct {
    uint32_t kick, snare, ghosts, hats, soft_hats;
    float kick_level, snare_level, ghost_level, hat_level, soft_hat, mix;
    uint8_t sweep, duck;
} Groove;

typedef struct {
    uint32_t centre, rim;
    float lilt, mix;
} FramePattern;

enum { DRUM_KICK, DRUM_SNARE, DRUM_HAT };
enum { ROTATE_NONE, ROTATE_SEED, ROTATE_PHRASE };
enum { WHEN_ALWAYS, WHEN_STEP, WHEN_PHRASE, WHEN_EARLY, WHEN_LATE };
typedef struct {
    uint32_t mask;
    float level, ramp;
    uint8_t start, cycle, every, drum, rotation, condition;
} DrumHit;
typedef struct {
    const DrumHit *hits;
    uint8_t count;
} DrumPhrase;
typedef struct {
    const DrumPhrase *phrases;
    uint8_t bars, count;
} DrumSection;
typedef struct {
    const DrumHit *hits;
    uint8_t count, sweep, phrase_bars;
    float wow, flutter, mix;
    const DrumSection *form;
    uint16_t form_bars;
} Breakbeat;
typedef struct {
    uint32_t phase_step;
    uint8_t sweep, rotate, fill_every;
    float level, decay, ghost, tap, hat, mix;
} Metal;
typedef struct {
    uint16_t rise, fall;
    float floor, span;
} Dynamics;

typedef struct { uint16_t attacks[2], accents[2]; } SteelPhrase;

typedef struct {
    uint8_t pool;
    int8_t pair;
    float lead_gain, bass_gain;
    uint8_t kit, hold;
    Dynamics dynamics;
    uint8_t noise, tape;
    uint32_t tape_min, tape_max;
    uint8_t pulse_bass;
    uint16_t hits[3];
    const SteelPhrase *steel_phrases;
    uint8_t steel_count;
    Beat beat;
    const Groove *groove;
    const FramePattern *frame;
    const Breakbeat *breakbeat;
    const Metal *metal;
    const char *chops;
    EffectPlan effects;
    float mix_level, pad_level;
    uint8_t seventh;
    uint32_t pad_bars;
} Playback;

static inline float dynamics_gain(const Dynamics *curve,unsigned tick) {
    if(!curve->rise) return curve->floor;
    unsigned period=curve->rise+curve->fall;
    unsigned t=tick%period;
    float amount=t<curve->rise ? (float)t/curve->rise : (float)(period-t)/curve->fall;
    return curve->floor+curve->span*amount;
}
