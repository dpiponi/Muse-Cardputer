#include "src/drums.h"
#include "src/hip_hop.h"
#include "src/folk.h"
#include "../compact_c/build/playback.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include "src/industrial.h"
#include "src/drum_sequencer.h"
enum { MUSIC_GOTH=27, MUSIC_TRANCE=0, MUSIC_FOLK=23,
       MUSIC_POST_PUNK=25, MUSIC_HIP_HOP=15 };

static void test_breaks(void) {
 const Breakbeat *pinwheel=performances[11][2].breakbeat;
 assert(pinwheel);
 Drums kit;
 float pitch=0;
 for(unsigned tick=0;tick<32;tick++) {
  unsigned off=0;
  for(unsigned sub=0;sub<4;sub++) {
   drums_init(&kit,42);
   unsigned end=breakbeat_block(&kit,pinwheel,42,tick,off,17561,&pitch);
   assert(end==((sub+1)*17561+3)/4);
   if(tick%16==15) assert(fabsf(kit.snare_amp-(.18f+.12f*sub))<1e-6f);
   if(sub==2) assert(kit.hat_amp==.105f);
   kit.hat_amp=0;
   assert(breakbeat_block(&kit,pinwheel,42,tick,off+1,17561,&pitch)==end);
   assert(kit.hat_amp==0);
   off=end;
  }
 }
 assert(pitch==0);
}

static void test_dynamics(void) {
 const Dynamics swell={112,16,.48f,.52f};
 assert(dynamics_gain(&swell,0)==.48f);
 assert(dynamics_gain(&swell,112)==1.f);
 assert(dynamics_gain(&swell,56)==dynamics_gain(&swell,120));
 assert(dynamics_gain(&swell,128)==.48f);
 const Dynamics flat={0,0,1.9f,0};
 assert(dynamics_gain(&flat,12345)==1.9f);
}
int main(void) {
 test_breaks();
 test_dynamics();
 for(unsigned count=2;count<=16;count++) {
  Steel steel={0};
  unsigned last=count, seen=0;
  for(unsigned i=0;i<100*count;i++) {
   if(i%count==0) seen=0;
   steel_draw(&steel,count,i*2654435761u);
   assert(steel.phrase<count && steel.phrase!=last);
   assert(!(seen & (1u<<steel.phrase)));
   seen|=1u<<steel.phrase;
   last=steel.phrase;
  }
 }
 const FramePattern *lilt=performances[MUSIC_FOLK][0].frame;
 const Groove *dance=performances[MUSIC_TRANCE][0].groove, *goth=performances[MUSIC_GOTH][0].groove;
 assert(lilt && dance && goth && dance->duck);
 assert(goth==performances[MUSIC_GOTH][2].groove);
 for(unsigned t=0;t<64;t++) {
  Drums kit; drums_init(&kit,42);
  drums_tick(&kit,performances[MUSIC_POST_PUNK][1].groove,t);
  assert(kit.snare_amp==(t%32==29?.38f:t%4==2?.93f:0.f));
  assert((kit.kick_amp>0)==(t%4==0 || t%16==11 || t%32==31));
  drums_init(&kit,42);
  drums_tick(&kit,goth,t);
  assert((kit.kick_amp>0)==(t%4==0 || t%16==15));
  assert(kit.hat_amp==(t%2?.07f:.04f));
 }
 for(unsigned bpm=82;bpm<=106;bpm++) {
  assert(folk_frames(bpm,lilt,0)+folk_frames(bpm,lilt,1)==2*(1440000u/bpm));
 }
 FrameDrum frame={0};
 frame_hit(&frame,lilt,1); assert(frame_sample(&frame)==0);
 for(unsigned hit=0;hit<=2;hit+=2) {
  frame_hit(&frame,lilt,hit);
  float energy=0;
  for(unsigned i=0;i<24000;i++) {
   float sample=frame_sample(&frame);
   assert(isfinite(sample) && fabsf(sample)<1);
   energy+=sample*sample;
  }
  assert(energy>1 && frame_sample(&frame)==0);
 }
 for(unsigned v=0;v<3;v++) {
  Drums kit; drums_init(&kit,1);
  for(unsigned t=0;t<32;t++) {
   unsigned count=0;
   for(unsigned off=0;off<17561;) {
    unsigned end=pattern_block(&kit,&performances[MUSIC_HIP_HOP][v].beat,1,t,off,17561);
    assert(end>off && end<=17561);
    off=end; count++;
   }
   assert(count==((v==0 && t%16==7)?3:2));
  }
 }
 static Effects sampler;
 sampler.enabled=1;
 for(unsigned i=0;i<1000;i++) sample_chops(&sampler,performances[MUSIC_HIP_HOP][2].chops,i==270?.5f:0,0,i,1000);
 assert(sample_chops(&sampler,performances[MUSIC_HIP_HOP][2].chops,0,3,729,1000)>.4f);
 assert(sample_chops(&sampler,performances[MUSIC_HIP_HOP][2].chops,0,7,270,1000)>.4f);
 Drums a,b;drums_init(&a,42);drums_init(&b,42);
 double kick=0,hat=0,tail=0;
 drums_tick(&a,dance,0);drums_tick(&b,dance,0);assert(drums_duck(&a)<.6f);
 for(int i=0;i<15000;i++){float x=drums_sample(&a),y=drums_sample(&b);assert(isfinite(x) && x==y && fabsf(x)<1);kick+=fabsf(x);}
 drums_tick(&a,dance,1);drums_tick(&b,dance,1);
 for(int i=0;i<3000;i++){float x=drums_sample(&a),y=drums_sample(&b);assert(isfinite(x) && x==y);hat+=fabsf(x);}
 for(int i=0;i<48000;i++) tail+=fabsf(drums_sample(&a));
 assert(kick>1 && hat>0.1 && tail<10 && drums_duck(&a)>.99f);
 drums_init(&a,17);drums_init(&b,17);
 drums_tick(&a,goth,2);drums_tick(&b,goth,2);
 assert(a.snare_amp>0 && a.kick_amp==0);double snare=0;
 for(int i=0;i<12000;i++) {float x=drums_sample(&a),y=drums_sample(&b);assert(isfinite(x) && x==y && fabsf(x)<1);snare+=fabsf(x);}
 assert(snare>1);
 drums_tick(&a,goth,4);assert(a.kick_amp>0);
 printf("Kick, hat and goth snare are finite and deterministic; state %zu bytes\n",sizeof(Drums));
 return 0;
}
