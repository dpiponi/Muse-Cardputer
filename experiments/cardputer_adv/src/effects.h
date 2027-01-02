#ifndef MUSE_EFFECTS_H
#define MUSE_EFFECTS_H
#include <stdint.h>
#include "performance.h"
#define CHORUS_BUFFER 1024
#define ECHO_BUFFER 24000
#define TAPE_CAPACITY (4u*ECHO_BUFFER)
typedef struct { int16_t value; uint8_t index; } TapePredictor;
#define REVERB_A 1559
#define REVERB_B 2137
#define REVERB_AP 347
enum { ROUTE_LEAD, ROUTE_BASS, ROUTE_DRUMS, ROUTE_MASTER };
enum { STAGE_DRIVE=1, STAGE_TREMOLO, STAGE_MOD, STAGE_ECHO, STAGE_REVERB, STAGE_PATCH };
enum { FX_OFF, FX_CHORUS, FX_PHASER };
typedef struct {
 float delay[CHORUS_BUFFER];
 int16_t echo[ECHO_BUFFER];
 int16_t reverb_a[REVERB_A], reverb_b[REVERB_B], reverb_ap[REVERB_AP];
 float previous_in[6], previous_out[6];
 float damp_a, damp_b;
 float tape_low, tape_smooth, tape_previous, tape_next;
 uint8_t tape_phase, tape;
 TapePredictor record, playback;
 uint32_t tape_pos, tape_length;
 uint16_t echo_read, echo_write, delay_frames;
 uint16_t reverb_pos_a, reverb_pos_b, reverb_pos_ap;
 float phase, phase_increment, wet, regen;
 float tremolo_phase, tremolo_increment, tremolo_depth;
 float saturation_drive, saturation_mix;
 float lead_drive, lead_trim, bass_drive, bass_trim;
 float echo_feedback, echo_mix, reverb_mix;
 float reverb_decay_a, reverb_decay_b;
 float send, damping, filtered, feedback_step;
 float bend_delay, bend_step;
 unsigned bend_pos;
 uint8_t bend_active;
 char label[24];
 uint8_t order[7];
 float (*custom)(float);
 uint16_t position; uint8_t mode, enabled, available, space, echo_enabled, reverb_enabled, tremolo, saturation, bass_saturation;
} Effects;
void effects_init(Effects *fx, const EffectPlan *plan, uint32_t seed, unsigned bpm);
void effects_set_levels(Effects *fx,float lead_gain,float bass_gain);
void effects_tick(Effects *,const EffectPlan *,unsigned tick,unsigned frames);
void effects_tape(Effects *fx,uint32_t seed,uint32_t low,uint32_t high);
float effects_process(Effects *fx,float input);
float effects_process_bass(const Effects *fx,float input);
const char *effects_name(const Effects *fx);
#endif
