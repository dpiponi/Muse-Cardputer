/* Compact adaptations inspired by Moodler's composite chorus and phaser.
   One shared instance is reused across genres. 48 kHz, mono. */
#include "effects.h"
#include <string.h>

/* Small deterministic mixer for independent per-effect choices. */
static uint32_t mix_seed(uint32_t x) {
 x^=x>>16; x*=0x7feb352du; x^=x>>15; x*=0x846ca68bu; return x^(x>>16);
}
static float unit(uint32_t x) { return (mix_seed(x)>>8)*(1.0f/16777216.0f); }
static void add_label(Effects *fx,const char *part) {
 if(fx->label[0])strcat(fx->label,"+");
 strcat(fx->label,part);
}
void effects_init(Effects *fx,const EffectPlan *plan,uint32_t seed,unsigned bpm) {
 memset(fx,0,sizeof(*fx));
 float mod=unit(seed^0x11a3u);
 fx->mode=mod<plan->chorus?FX_CHORUS:mod<plan->phaser?FX_PHASER:FX_OFF;
 fx->echo_enabled=unit(seed^0x22b7u)<plan->echo;
 fx->reverb_enabled=unit(seed^0x229du)<plan->reverb;
 fx->space=fx->echo_enabled || fx->reverb_enabled;
 fx->tremolo=unit(seed^0x33cbu)<plan->tremolo;
 fx->saturation=unit(seed^0x44dfu)<plan->saturation;
 fx->bass_saturation=fx->saturation && plan->bass_drive;
 fx->available=(fx->mode!=FX_OFF || fx->space || fx->tremolo || fx->saturation);
 fx->enabled=fx->available;
 if(bpm<60)bpm=60; if(bpm>255)bpm=255;
 unsigned beats=plan->tremolo_beats;
 fx->tremolo_increment=(float)bpm/(60.0f*48000.0f*beats);
 fx->tremolo_depth=0.35f+0.30f*unit(seed^0x55e3u);
 fx->delay_frames=(uint16_t)(48000u*30u/bpm);
 /* Berlin-school sequences alternate between eighth and dotted-eighth echoes. */
 if(unit(seed^0xdd83u)<plan->dotted) {
  unsigned dotted=(unsigned)fx->delay_frames*3u/2u;
  if(dotted<=ECHO_BUFFER) fx->delay_frames=(uint16_t)dotted;
 }
 fx->echo_read=(uint16_t)((ECHO_BUFFER-fx->delay_frames)%ECHO_BUFFER);
 fx->phase_increment=(0.20f+0.35f*unit(seed^0x66f7u))/48000.0f;
 fx->wet=fx->mode==FX_PHASER ? 0.38f+0.20f*unit(seed^0x770bu)
                              : 0.35f+0.30f*unit(seed^0x770bu);
 fx->saturation_drive=14.f+10.f*unit(seed^0x881fu);
 fx->saturation_mix=.74f+.20f*unit(seed^0x9933u);
 effects_set_levels(fx,.5f,.2f);
 memcpy(fx->order,plan->order,sizeof fx->order);
 fx->echo_feedback=plan->feedback_low+(plan->feedback_high-plan->feedback_low)*unit(seed^0xaa47u);
 fx->send=1;
 fx->damping=plan->damping;
 if(plan->loop_min)
  fx->tape_length=plan->loop_min+mix_seed(seed)%(1+plan->loop_max-plan->loop_min);
 fx->echo_mix=0.22f+0.18f*unit(seed^0xbb5bu);
 fx->reverb_mix=0.20f+0.24f*unit(seed^0xcc6fu);
 if(plan->slow_sweep && fx->mode==FX_PHASER) {
  fx->phase_increment=(.095f+.085f*unit(seed^0x38bu))/48000.f;
  fx->regen=.50f+.16f*unit(seed^0xa32u);
  fx->wet=.5f;
 }
 if(plan->echo_mix) fx->echo_mix=plan->echo_mix;
 if(plan->reverb_mix) fx->reverb_mix=plan->reverb_mix;
 fx->reverb_decay_a=plan->reverb_decay?plan->reverb_decay:.74f;
 fx->reverb_decay_b=plan->reverb_decay?plan->reverb_decay+.03f:.77f;
 if(fx->order[0]) {
  for(unsigned i=0;i<6 && fx->order[i];i++) {
   switch(fx->order[i]) {
    case STAGE_DRIVE: if(fx->saturation)add_label(fx,"Sat"); break;
    case STAGE_TREMOLO: if(fx->tremolo)add_label(fx,"Tr"); break;
    case STAGE_MOD: if(fx->mode)add_label(fx,fx->mode==FX_CHORUS?"Ch":"Ph"); break;
    case STAGE_ECHO: if(fx->echo_enabled)add_label(fx,"Ec"); break;
    case STAGE_PATCH: fx->available=fx->enabled=1; add_label(fx,"FX"); break;
    case STAGE_REVERB: if(fx->reverb_enabled)add_label(fx,"Rv"); break;
   }
  }
  return;
 }
 if(fx->mode==FX_CHORUS)add_label(fx,"Ch");
 if(fx->mode==FX_PHASER)add_label(fx,"Ph");
 if(fx->echo_enabled)add_label(fx,"Ec");
 if(fx->reverb_enabled)add_label(fx,"Rv");
 if(fx->tremolo)add_label(fx,"Tr");
 if(fx->saturation)add_label(fx,"Sat");
}
/* One target per bar, with a continuous ramp over its eight eighths. */
void effects_tick(Effects *fx,const EffectPlan *p,unsigned tick,unsigned frames) {
 fx->send=(p->throws & (1u<<(tick%32)))?1.f:0.f;
 if(p->bend_every) {
  // Move the tap out and back over the last two beats of the phrase.
  unsigned period=8u*p->bend_every;
  unsigned phase=tick%period;
  fx->bend_active=phase>=period-4;
  if(fx->bend_active) {
   static const float shape[]={0.f,.5f,1.f,.5f,0.f};
   unsigned point=phase-(period-4);
   float base=fx->delay_frames;
   float target=base*(1.f+p->bend_amount);
   if(target>ECHO_BUFFER) target=ECHO_BUFFER;
   fx->bend_delay=base+(target-base)*shape[point];
   fx->bend_step=(target-base)*(shape[point+1]-shape[point])/frames;
   fx->bend_pos=0;
  }
 }
 if(!p->ride_count) return;
 unsigned bar=(tick/8)%p->ride_count;
 float start=p->ride[bar], end=p->ride[(bar+1)%p->ride_count];
 float step=(end-start)*.125f;
 fx->echo_feedback=start+step*(tick%8);
 fx->feedback_step=step/frames;
}

static inline float darken(Effects *fx,float sample) {
 if(fx->damping==0) return sample;
 fx->filtered+=(1.f-.98f*fx->damping)*(sample-fx->filtered);
 return fx->filtered;
}

const char *effects_name(const Effects *fx) { return fx->enabled?fx->label:"Off"; }
/* Patches have very different raw levels. Drive the shaper from their
   calibrated mix levels, then undo that scaling before the rest of the rack.
   The user bass control stays downstream so it cannot change the distortion. */
void effects_set_levels(Effects *fx,float lead_gain,float bass_gain) {
 if(lead_gain<=0) lead_gain=.5f;
 if(bass_gain<=0) bass_gain=.2f;
 fx->lead_drive=fx->saturation_drive*lead_gain;
 fx->bass_drive=fx->saturation_drive*bass_gain;
 fx->lead_trim=.175f/lead_gain;
 fx->bass_trim=.125f/bass_gain;
}

static inline float saturate(float input,float drive,float trim,float mix) {
 float x=input*drive;
 if(x>1)x=1; if(x< -1)x=-1;
 float soft=x-x*x*x*(1.0f/3.0f);
 return input+mix*(soft*trim-input);
}
float effects_process_bass(const Effects *fx,float input) {
 return fx->enabled && fx->bass_saturation?saturate(input,fx->bass_drive,fx->bass_trim,fx->saturation_mix):input;
}
/* 16-bit delay storage halves memory while the DSP remains floating-point. */
static int16_t pack(float x) {
 if(x>0.999969f)x=0.999969f; if(x< -1.0f)x=-1.0f;
 return (int16_t)(x*32767.0f);
}
static float unpack(int16_t x) { return x*(1.0f/32768.0f); }

/* Called after effects_init. Reuse the echo memory at 4 kHz. */
void effects_tape(Effects *fx,uint32_t seed,uint32_t low,uint32_t high) {
 fx->order[0]=0; /* Tape replaces any previously ordered rack. */
 fx->tape=fx->available=fx->enabled=fx->space=fx->reverb_enabled=1;
 fx->echo_enabled=0;
 fx->mode=FX_CHORUS;
 fx->phase_increment=.034f/48000.f;
 if(high>TAPE_CAPACITY) high=TAPE_CAPACITY;
 if(!low || low>high) low=high?high:1;
 fx->tape_length=high>=low?low+mix_seed(seed)%(high-low+1):1;
 /* Keep the feedback range chosen by effects_init from the score. */
 fx->reverb_mix=.54f;
 strcpy(fx->label,"Tape+Ch+Rv");
}

/* IMA ADPCM. Playback follows the exact same sequence of codes as the
   recorder, one lap later. Neither predictor resets at the splice.
   Empty memory decodes to silence at the initial step size. */
static const int16_t steps[]={
 7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,
 34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,
 157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,
 724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,
 3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,
 15289,16818,18500,20350,22385,24623,27086,29794,32767
};

static int16_t advance(TapePredictor *p,unsigned code) {
 static const int8_t adjust[]={-1,-1,-1,-1,2,4,6,8};
 int step=steps[p->index], delta=step>>3;
 if(code&4) delta+=step;
 if(code&2) delta+=step>>1;
 if(code&1) delta+=step>>2;
 int value=p->value+((code&8)?-delta:delta);
 int index=p->index+adjust[code&7];
 p->index=index<0?0:index>88?88:index;
 p->value=value<-32768?-32768:value>32767?32767:value;
 return p->value;
}

static unsigned encode(TapePredictor *p,int16_t sample) {
 int diff=sample-p->value, step=steps[p->index];
 unsigned code=0;
 if(diff<0) { code=8; diff=-diff; }
 if(diff>=step) { code|=4; diff-=step; }
 if(diff>=(step>>1)) { code|=2; diff-=step>>1; }
 if(diff>=(step>>2)) code|=1;
 advance(p,code);
 return code;
}

static float tape_loop(Effects *fx,float input) {
 /* Filter before decimation and interpolate the return at speaker rate.
    The two low-pass stages progressively darken successive passes. */
 fx->tape_low+=.14f*(fx->send*input-fx->tape_low);
 fx->tape_smooth+=.14f*(fx->tape_low-fx->tape_smooth);
 if(!fx->tape_phase) {
  fx->tape_previous=fx->tape_next;
  unsigned char *byte=(unsigned char *)fx->echo+fx->tape_pos/2;
  unsigned shift=4*(fx->tape_pos&1);
  unsigned old=(*byte>>shift)&15u;
  fx->tape_next=unpack(advance(&fx->playback,old));
  float returning=.8f*fx->tape_next+.2f*fx->tape_previous;
  unsigned code=encode(&fx->record,pack(.72f*fx->tape_smooth+fx->echo_feedback*darken(fx,returning)));
  *byte=(*byte & ~(15u<<shift)) | (code<<shift);
  if(++fx->tape_pos==fx->tape_length)fx->tape_pos=0;
 }
 float out=fx->tape_previous+(fx->tape_next-fx->tape_previous)*(fx->tape_phase/12.f);
 if(++fx->tape_phase==12)fx->tape_phase=0;
 return input+(fx->tape?.94f:fx->echo_mix)*out;
}

static inline float tremolo(Effects *fx,float input) {
 if(fx->tremolo) {
  float t=fx->tremolo_phase<0.5f?2.0f*fx->tremolo_phase:2.0f-2.0f*fx->tremolo_phase;
  float smooth=t*t*(3.0f-2.0f*t);
  input*=1.0f-fx->tremolo_depth+fx->tremolo_depth*smooth;
  fx->tremolo_phase+=fx->tremolo_increment;
  if(fx->tremolo_phase>=1.0f)fx->tremolo_phase-=1.0f;
 }
 return input;
}
static inline float modulation(Effects *fx,float input) {
 float triangle=fx->phase<0.5f?fx->phase*2.0f:2.0f-fx->phase*2.0f;
 fx->phase+=fx->phase_increment; if(fx->phase>=1.0f)fx->phase-=1.0f;
 float wet=input;
 if(fx->mode==FX_CHORUS) {
  /* Two oppositely moving interpolated taps, roughly 5–18 ms. */
  float offsets[2]={250.0f+300.0f*triangle,540.0f+300.0f*(1.0f-triangle)};
  wet=0.0f;
  for(unsigned i=0;i<2;i++) {
   unsigned whole=(unsigned)offsets[i]; float fraction=offsets[i]-whole;
   unsigned a=(fx->position-whole)&(CHORUS_BUFFER-1);
   unsigned b=(a-1)&(CHORUS_BUFFER-1);
   wet+=0.5f*(fx->delay[a]+fraction*(fx->delay[b]-fx->delay[a]));
  }
  fx->delay[fx->position]=input; fx->position=(fx->position+1)&(CHORUS_BUFFER-1);
 } else if(fx->mode==FX_PHASER) {
  /* Six stable first-order all-pass stages, mixed with the dry lead. */
  float coefficient=0.08f+0.83f*triangle; wet=input;
  if(fx->regen>0) {
   /* Sweep the cancellation notches through the midrange. Keep dry
      and filtered levels close so the notches remain audible. */
   coefficient=-.985f+.42f*triangle*triangle;
   wet=.8f*input+fx->regen*fx->previous_out[5];
  }
  for(unsigned i=0;i<6;i++) {
   float y=coefficient*wet+fx->previous_in[i]-coefficient*fx->previous_out[i];
   fx->previous_in[i]=wet; fx->previous_out[i]=y; wet=y;
  }
 }
 float result=fx->mode==FX_OFF?input:input*(1.0f-fx->wet)+wet*fx->wet;
 return result;
}
static inline float echo(Effects *fx,float result) {
 float source=result;
 if(fx->echo_enabled) {
  fx->echo_feedback+=fx->feedback_step;
  if(fx->tape_length) return tape_loop(fx,result);
  float echo;
  if(fx->bend_active) {
   // A moving tap bends the signal already in the feedback loop.
   float delay=fx->bend_delay+fx->bend_step*fx->bend_pos++;
   if(delay>ECHO_BUFFER) delay=ECHO_BUFFER;
   unsigned whole=(unsigned)delay;
   float fraction=delay-whole;
   unsigned newer=fx->echo_write+ECHO_BUFFER-whole;
   if(newer>=ECHO_BUFFER) newer-=ECHO_BUFFER;
   unsigned older=newer?newer-1:ECHO_BUFFER-1;
   echo=unpack(fx->echo[newer]);
   echo+=fraction*(unpack(fx->echo[older])-echo);
  } else echo=unpack(fx->echo[fx->echo_read]);
  fx->echo[fx->echo_write]=pack(fx->send*result+darken(fx,echo)*fx->echo_feedback);
  if(++fx->echo_read==ECHO_BUFFER)fx->echo_read=0;
  if(++fx->echo_write==ECHO_BUFFER)fx->echo_write=0;
  source=result+echo*fx->echo_mix;
 }
 return source;
}
static inline float reverb(Effects *fx,float source) {
 if(fx->reverb_enabled) {
  /* Two damped combs and a short all-pass provide a compact reverb. */
  float a=unpack(fx->reverb_a[fx->reverb_pos_a]);
  float b=unpack(fx->reverb_b[fx->reverb_pos_b]);
  fx->damp_a=0.65f*fx->damp_a+0.35f*a;
  fx->damp_b=0.65f*fx->damp_b+0.35f*b;
  fx->reverb_a[fx->reverb_pos_a]=pack(source*0.35f+fx->reverb_decay_a*fx->damp_a);
  fx->reverb_b[fx->reverb_pos_b]=pack(source*0.35f+fx->reverb_decay_b*fx->damp_b);
  if(++fx->reverb_pos_a==REVERB_A)fx->reverb_pos_a=0;
  if(++fx->reverb_pos_b==REVERB_B)fx->reverb_pos_b=0;
  float mixed=(a+b)*0.5f, previous=unpack(fx->reverb_ap[fx->reverb_pos_ap]);
  float reverberated=previous-0.5f*mixed;
  fx->reverb_ap[fx->reverb_pos_ap]=pack(mixed+0.5f*reverberated);
  if(++fx->reverb_pos_ap==REVERB_AP)fx->reverb_pos_ap=0;
  source+=fx->reverb_mix*reverberated;
 }
 return source;
}

float effects_process(Effects *fx,float input) {
 if(!fx->enabled) return input;
 if(!fx->order[0]) {
  if(fx->saturation) input=saturate(input,fx->lead_drive,fx->lead_trim,fx->saturation_mix);
  input=modulation(fx,tremolo(fx,input));
  return reverb(fx,fx->tape?tape_loop(fx,input):echo(fx,input));
 }
 for(unsigned i=0; i<6 && fx->order[i]; ++i) {
  switch(fx->order[i]) {
   case STAGE_DRIVE:
    if(fx->saturation) input=saturate(input,fx->lead_drive,fx->lead_trim,fx->saturation_mix);
    break;
   case STAGE_TREMOLO: input=tremolo(fx,input); break;
   case STAGE_MOD: input=modulation(fx,input); break;
   case STAGE_ECHO: input=echo(fx,input); break;
   case STAGE_PATCH: if(fx->custom) input=fx->custom(input); break;
   case STAGE_REVERB: input=reverb(fx,input); break;
  }
 }
 return input;
}
