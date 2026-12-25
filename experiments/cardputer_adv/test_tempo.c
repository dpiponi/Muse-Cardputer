#include "../compact_c/music.h"
#include "src/effects.h"
#include "../compact_c/build/playback.h"
#include <assert.h>
#include <stdio.h>
static const unsigned bounds[][2]={
 {84,124},{100,124},{102,152},{60,72},{72,126},
 {138,162},{118,142},{84,108},{72,126},{128,144},{108,132},{96,128},{72,96},{92,124},{112,136},{80,112},{82,106},{84,120},{72,132},{72,144},{105,140},{142,208},{112,144},{86,148},{60,102},{60,124}
};
int main(void) {
 static Effects fx;
 for(unsigned genre=0;genre<MUSIC_GENRE_COUNT;genre++) {
  unsigned lo=1000,hi=0;
  for(unsigned seed=0;seed<200;seed++) {
   Music a,b; music_init_genre(&a,seed,genre); music_init_genre(&b,seed,genre);
   unsigned bpm=music_bpm(&a);
   assert(bpm==music_bpm(&b));
   if(genre<sizeof(bounds)/sizeof(bounds[0])) assert(bpm>=bounds[genre][0] && bpm<=bounds[genre][1]);
   if(bpm<lo)lo=bpm;if(bpm>hi)hi=bpm;
   effects_init(&fx,&performances[genre][a.generator].effects,seed,bpm);
   unsigned eighth=48000u*30u/bpm;
   assert(fx.delay_frames==eighth || (performances[genre][a.generator].effects.dotted && fx.delay_frames==eighth*3u/2u));
  }
  if(genre<sizeof(bounds)/sizeof(bounds[0])) assert(lo<hi);
  printf("%s: %u–%u BPM; echo follows selected tempo\n",music_genre_name(genre),lo,hi);
 }
 return 0;
}
