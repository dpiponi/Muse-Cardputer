#include "src/effects.h"
#include "src/noise.h"
#include "../compact_c/build/playback.h"
#include "../compact_c/build/genre_count.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
enum { MUSIC_TRANCE=0, MUSIC_SEVENTIES=5, MUSIC_CHIPTUNE=6, MUSIC_BERLIN_SCHOOL=7,
       MUSIC_AMBIENT=8, MUSIC_NOISE=14, MUSIC_POST_PUNK=25, MUSIC_SPACE_ROCK=26 };
int main(void) {
 static Effects a,b;
 EffectPlan bend={.echo=1,.echo_mix=1,.tremolo_beats=2,.bend_amount=.20f,.bend_every=2};
 effects_init(&a,&bend,42,120);
 effects_tick(&a,&bend,11,12000);
 assert(!a.bend_active);
 effects_tick(&a,&bend,12,12000);
 assert(a.bend_active && a.bend_delay==12000);
 /* At a half-sample offset, interpolate between the two stored samples. */
 a.bend_pos=5;
 a.echo[ECHO_BUFFER-12000]=16384;
 assert(fabsf(effects_process(&a,0)-.25f)<.001f);
 effects_tick(&a,&bend,14,12000);
 assert(a.bend_active && fabsf(a.bend_delay-14400)<.01f && a.bend_step<0.f);
 effects_tick(&a,&bend,16,12000);
 assert(!a.bend_active);
 EffectPlan chain={.echo=1,.tremolo=1,.tremolo_beats=1,
                   .order={STAGE_ECHO,STAGE_TREMOLO},.feedback_low=.5f,.feedback_high=.6f};
 effects_init(&a,&chain,42,120);
 assert(!strcmp(effects_name(&a),"Ec+Tr"));
 assert(a.echo_feedback>=.5f && a.echo_feedback<=.6f);
 chain.order[0]=STAGE_TREMOLO; chain.order[1]=STAGE_ECHO;
 effects_init(&b,&chain,42,120);
 assert(!strcmp(effects_name(&b),"Tr+Ec") && a.echo_feedback==b.echo_feedback);
 float difference=0;
 for(unsigned i=0;i<24000;i++) {
  float sample=i==0?.4f:0;
  difference+=fabsf(effects_process(&a,sample)-effects_process(&b,sample));
 }
 assert(difference>.01f);
 for(unsigned genre=0;genre<MUSIC_GENRE_COUNT;genre++) {
  effects_init(&a,&performances[genre][0].effects,42,120);effects_init(&b,&performances[genre][0].effects,42,120);
  assert(a.delay_frames==12000 || (performances[genre][0].effects.dotted && a.delay_frames==18000));
  assert(a.mode==b.mode); assert(strcmp(effects_name(&a),effects_name(&b))==0);
  double diff=0,tail=0;
  for(int i=0;i<200000;i++) {
   float input=i<48000?0.35f*sinf(6.2831853f*440.0f*i/48000.0f):0;
   float x=effects_process(&a,input),y=effects_process(&b,input);
   assert(isfinite(x) && fabsf(x)<2 && x==y);
   diff+=fabsf(x-input); if(i>=48000)tail+=fabsf(x);
  }
  if(a.available) {
   assert(diff>1); if(a.mode!=FX_OFF || a.echo_enabled || a.reverb_enabled) assert(tail>0);
   a.enabled=0; assert(effects_process(&a,.37f)==.37f); assert(effects_process_bass(&a,.37f)==.37f);
  } else assert(diff==0);
  printf("genre %u: %s stable, deterministic, bypass works\n",genre,effects_name(&b));
 }
 for(unsigned seed=0;seed<12;seed++) {
  effects_init(&a,&performances[MUSIC_SEVENTIES][0].effects,seed,105);
  assert(a.mode==FX_PHASER && a.enabled && a.regen>=.5f);
  float peak=0;
  for(int i=0;i<600000;i++) {
   float y=effects_process(&a,i<480000?((i%97)<48?.15f:-.15f):0.f);
   assert(isfinite(y) && fabsf(y)<2);
   if(fabsf(y)>peak) peak=fabsf(y);
  }
  assert(peak>.1f);
  a.enabled=0;assert(effects_process(&a,.42f)==.42f);
 }
 const unsigned tempos[]={60,64,90,120,180};
 for(unsigned k=0;k<sizeof(tempos)/sizeof(tempos[0]);k++) {
  effects_init(&a,&performances[MUSIC_TRANCE][0].effects,42,tempos[k]);
  a.enabled=1;a.mode=FX_OFF;a.saturation=0;a.tremolo=0;
  a.echo_enabled=1;a.reverb_enabled=0;a.echo_feedback=.38f;
  unsigned frames=48000u*30u/tempos[k]; assert(a.delay_frames==frames);
  for(unsigned i=0;i<=frames;i++) effects_process(&a,i==0?.5f:0.0f);
  unsigned location=frames%ECHO_BUFFER;
  assert(a.echo[location]>5000 && a.echo[location]<7000);
 }
 puts("Echo feedback occurs after one eighth note at five tempos");
 /* A closed send passes dry input and old returns, but records no new hit. */
 static const float targets[]={.25f,.95f};
 EffectPlan send={.echo=1,.echo_mix=1,.throws=1,.ride=targets,.ride_count=2,
                  .tremolo_beats=1,.damping=.7f};
 effects_init(&a,&send,7,120);
 for(unsigned tick=0;tick<16;tick++) {
  effects_tick(&a,&send,tick,12000);
  for(unsigned i=0;i<12000;i++) {
   float x=effects_process(&a,(i==0 && tick<2)?.5f:0);
   assert(isfinite(x));
   if(i==0 && tick==1) assert(x>.99f && x<=1.f);
   if(i==0 && tick==2) assert(x>.04f && x<.1f);
   if(i==1 && tick==2) assert(x>.02f);
  }
  if(tick==7) assert(fabsf(a.echo_feedback-.95f)<.002f);
 }
 assert(fabsf(a.echo_feedback-.25f)<.002f);
 puts("Echo throws retain tails, filter repeats and ride back down");
 /* Isolate post-punk tremolo: at 120 BPM one cycle is 24000 samples. */
 effects_init(&a,&performances[MUSIC_POST_PUNK][0].effects,42,120);a.enabled=1;a.mode=FX_OFF;
 a.echo_enabled=0;a.reverb_enabled=0;a.saturation=0;a.tremolo=1;
 float first=0,mid=0,last=0;
 for(int i=0;i<=24000;i++) {
  float x=effects_process(&a,1.0f);
  if(i==0) first=x; if(i==12000)mid=x; if(i==24000)last=x;
 }
 assert(first<.7f && mid>.98f && fabsf(last-first)<.02f);
 a.enabled=0;assert(effects_process(&a,0.37f)==0.37f);
 puts("Tremolo follows the tempo and bypass restores the dry signal");
 /* Each eligible effect must appear and disappear across seeds. */
 unsigned sat=0,chorus=0,echo=0,reverb=0,tremolo=0,phaser=0;
 float min_drive=100,max_drive=0;
 EffectPlan varying={.saturation=.6f,.chorus=.8f,.echo=.65f,.reverb=.7f,.tremolo_beats=2};
 for(unsigned seed=0;seed<500;seed++) {
  effects_init(&a,&varying,seed,110); sat+=a.saturation; chorus+=a.mode==FX_CHORUS;
  echo+=a.echo_enabled;reverb+=a.reverb_enabled;
  if(a.saturation) {if(a.saturation_drive<min_drive)min_drive=a.saturation_drive; if(a.saturation_drive>max_drive)max_drive=a.saturation_drive;}
  effects_init(&a,&performances[MUSIC_SPACE_ROCK][0].effects,seed,96);phaser+=a.mode==FX_PHASER;tremolo+=a.tremolo;
 }
 assert(sat>0 && sat<500 && chorus>0 && chorus<500);
 assert(echo>0 && echo<500 && reverb>0 && reverb<500);
 assert(phaser>0 && phaser<500 && tremolo>0 && tremolo<500);
 assert(max_drive-min_drive>0.5f);
 effects_init(&a,&performances[MUSIC_POST_PUNK][0].effects,1,130);a.enabled=1;a.saturation=1;a.bass_saturation=1;
 /* Same calibrated signal with two different raw patch levels. */
 a.mode=FX_OFF; a.echo_enabled=a.reverb_enabled=a.tremolo=0;
 effects_set_levels(&a,.75f,.25f);
 float quiet=effects_process(&a,.2f)*.75f;
 float low=effects_process_bass(&a,.6f)*.25f;
 effects_set_levels(&a,.375f,.125f);
 assert(fabsf(effects_process(&a,.4f)*.375f-quiet)<1e-6f);
 assert(fabsf(effects_process_bass(&a,1.2f)*.125f-low)<1e-6f);
 /* Require actual peak compression, not a linear volume boost. */
 assert(quiet>0 && quiet<1.55f*.375f*effects_process(&a,.2f));
 assert(low>0 && low<1.55f*.125f*effects_process_bass(&a,.6f));
 a.enabled=0;
 assert(effects_process_bass(&a,.6f)==.6f && effects_process(&a,.2f)==.2f);
 const Playback *garden=&performances[MUSIC_AMBIENT][1];
 effects_init(&a,&garden->effects,42,65);effects_tape(&a,42,garden->tape_min,garden->tape_max);
 a.mode=FX_OFF; a.reverb_enabled=0;
 assert(a.tape_length>=26000 && a.tape_length<=42000);
 assert(a.echo_feedback>=.89f && a.echo_feedback<=.93f);
 assert(sizeof a.echo==48000);
 unsigned period=a.tape_length*12u;
 double energy[4]={0};
 for(unsigned i=0;i<4*period;i++) {
  float x=effects_process(&a,i<480?.2f:0);
  assert(isfinite(x));
  if(i>=480 && i<period) assert(x==0);
  energy[i/period]+=fabsf(x);
 }
 assert(energy[1]>1 && energy[2]<energy[1] && energy[3]<energy[2] && energy[3]>1);
 puts("Tape loop returns on time and decays across passes");
 /* The delayed decoder must reproduce the previous lap's predictor
    even when the last code uses only half of the final byte. */
 for(unsigned length=TAPE_CAPACITY-1;length<=TAPE_CAPACITY;length++) {
  effects_init(&a,&performances[MUSIC_AMBIENT][1].effects,47,70);
  effects_tape(&a,47,length,length);
  a.mode=FX_OFF; a.reverb_enabled=0;
  TapePredictor prior={0};
  for(unsigned lap=0;lap<4;lap++) {
   for(unsigned i=0;i<length*12;i++) {
    float dry=.21f*sinf(i*.044f);
    float y=effects_process(&a,dry);
    assert(isfinite(y));
    if(!lap) assert(y==dry);
   }
   assert(!a.tape_pos && a.playback.index==prior.index && a.playback.value==prior.value);
   prior=a.record;
  }
 }
 for(unsigned variant=0;variant<3;variant++) {
  NoiseLayer v,w;
  noise_init(&v,variant,83);noise_init(&w,variant,83);
  effects_init(&a,&performances[MUSIC_NOISE][0].effects,83,100);effects_init(&b,&performances[MUSIC_NOISE][0].effects,83,100);
  assert(!a.echo_enabled);
  float prev=0; double diff=0;
  for(unsigned bar=0;bar<24;bar++) {
   noise_tick(&v,bar*8);noise_tick(&w,bar*8);
   assert(fabsf(v.target-prev)<.34f);prev=v.target;
   if(bar%8==0 || bar%8==7) assert(prev==0);
   if(bar%8==4) assert(prev==1);
   for(unsigned i=0;i<48000;i++) {
    float x=noise_sample(&v,&a,.05f,1);
    float y=noise_sample(&w,&b,.05f,bar!=4);
    assert(isfinite(x) && fabsf(x)<1);
    if(bar==4 && i>10000) {assert(fabsf(y-.05f)<.00001f);diff+=fabsf(x-y);}
    if(bar>=6) assert(fabsf(x-y)<.0001f);
   }
  }
  assert(diff>100);
 }
 unsigned berlin_echo=0,regular=0,dotted=0;
 for(unsigned seed=0;seed<500;seed++) {
  effects_init(&a,&performances[MUSIC_BERLIN_SCHOOL][2].effects,seed,110);berlin_echo+=a.echo_enabled;
  if(a.delay_frames==13090)regular++; if(a.delay_frames==19635)dotted++;
 }
 assert(berlin_echo>350 && berlin_echo<500 && regular>0 && dotted>0);
 puts("Berlin school varies between eighth and dotted-eighth echo");
 puts("Saturation and other effects vary by seed, including drive and bass processing");
 printf("Shared effect state: %zu bytes\n",sizeof(Effects));
 return 0;
}
