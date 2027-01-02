#include "../compact_c/music.h"
#include "src/effects.h"
#include "../compact_c/build/playback.h"
#include <assert.h>
#include <stdio.h>
static const unsigned bounds[][2]={
 {128,144},{84,124},{102,152},{100,124},{108,132},
 {72,132},{138,162},{72,126},{60,72},{105,140},{112,144},{96,128},{112,136},{80,112},{84,120},{72,144},{60,102},{86,148},{72,126},
 [MUSIC_PERCUSSION]={68,122}, [MUSIC_FILM]={72,96}, [MUSIC_MINIMAL]={92,124},
 [MUSIC_THRASH_METAL]={142,208}, [MUSIC_FOLK]={82,106}, [MUSIC_SACRED]={60,124},
 [MUSIC_POST_PUNK]={118,142}, [MUSIC_SPACE_ROCK]={84,108}, [MUSIC_GOTH]={100,124},
 [MUSIC_PROG_ROCK]={72,138}, [MUSIC_JUNGLE]={158,180},
 [MUSIC_SPACE_ROCK_REVIVAL]={90,145}, [MUSIC_RADIOPHONIC]={68,123},
 [MUSIC_SPACE_DISCO]={112,138}, [MUSIC_SYNTH_PROG]={74,130}, [MUSIC_WEIGHTLESS]={130,150}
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
