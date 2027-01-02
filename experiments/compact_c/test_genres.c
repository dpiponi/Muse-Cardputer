#include "music.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

static void check_ringing(void) {
 const unsigned rounds[]={77,76,74,72,71,69};
 unsigned first_block[16];
 int varied=0;
 for(unsigned seed=0;seed<128;seed++) {
  Music m;
  music_init_genre_variant(&m,seed,MUSIC_PERCUSSION,0);
  assert(music_uses_permutation_rows(&m));
  unsigned rows[16], previous[6]={0};
  for(unsigned row=0;row<=16;row++) {
   unsigned seen=0, packed=0, order[6];
   for(unsigned at=0;at<6;at++) {
    MusicEvent e=music_next(&m);
    assert(e.melody_on+e.bass_on==1);
    unsigned pitch=e.bass_on?e.bass:e.melody, bell=0;
    while(bell<6 && rounds[bell]!=pitch) ++bell;
    assert(bell<6 && !(seen & (1u<<bell)));
    seen|=1u<<bell;
    order[at]=bell;
    packed|=bell<<(3*at);
    if(row==0 || row==16) assert(bell==at);
   }
   MusicEvent gap=music_next(&m);
   assert(!gap.melody_on && !gap.bass_on);
   if(row) for(unsigned i=0;i<6;i++) {
    if(order[i]==previous[i]) continue;
    assert(i+1<6 && order[i]==previous[i+1] && order[i+1]==previous[i]);
    ++i;
   }
   memcpy(previous,order,sizeof order);
   if(row==16) break;
   for(unsigned old=0;old<row;old++) assert(rows[old]!=packed);
   rows[row]=packed;
   if(!seed) first_block[row]=packed;
   else varied|=first_block[row]!=packed;
  }
 }
 assert(varied);
}

int main(void) {
 check_ringing();
 for(unsigned variant=0;variant<3;variant++) {
  unsigned leaps=0;
  unsigned palette=variant==1?0x295u:0x4a9u; /* Major or minor pentatonic. */
  for(unsigned seed=0;seed<32;seed++) {
   Music m;
   music_init_genre_variant(&m,seed,MUSIC_WEIGHTLESS,variant);
   unsigned tonic=music_chord_root(&m)%12, previous=0;
   for(unsigned tick=0;tick<256;tick++) {
    MusicEvent event=music_next(&m);
    if(!event.melody_on) continue;
    assert(palette & (1u<<((event.melody+12-tonic)%12)));
    if(previous && (event.melody>=previous+10 || previous>=event.melody+10)) ++leaps;
    previous=event.melody;
   }
  }
  assert(leaps>0);
 }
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
  assert(diff>0 && active>0 && (music_uses_permutation_rows(&a) || chords==31));
  printf("%s: deterministic; different seed varies notes or harmony\n",music_genre_name(g));
 }
 return 0;
}
