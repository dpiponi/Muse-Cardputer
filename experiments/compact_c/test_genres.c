#include "music.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
int main(void) {
 for(unsigned g=0;g<MUSIC_GENRE_COUNT;g++) {
  Music a,b,c;music_init_genre(&a,17,g);music_init_genre(&b,17,g);music_init_genre(&c,18,g);
  unsigned diff=0,active=0,chords=0;assert(strlen(music_genre_name(g))>0);
  assert(music_genre_bpm(g)>=60 && music_genre_bpm(g)<=180);
  for(unsigned t=0;t<10000;t++) {
   MusicEvent x=music_next(&a),y=music_next(&b),z=music_next(&c);
   assert(x.tick==t && x.chord<5 && x.section<3 && x.melody>=48 && x.melody<100 && x.bass>=30 && x.bass<90);
   assert(x.melody==y.melody && x.chord==y.chord && x.section==y.section && x.melody_on==y.melody_on);
   diff+=(x.melody!=z.melody || x.chord!=z.chord);active+=x.melody_on;chords|=1u<<x.chord;
  }
  assert(diff>0 && active>0 && chords==31);
  printf("%s: deterministic; different seed varies notes or harmony\n",music_genre_name(g));
 }
 return 0;
}
