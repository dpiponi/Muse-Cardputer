#include "music.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
static const unsigned chord_masks[5][5]={
 {0x211,0x221,0x224,0x910,0x091}, {0x211,0x884,0x224,0x890,0x091},
 {0x091,0x211,0x221,0x884,0x890}, {0x211,0x424,0x224,0x484,0x091},
 {0x211,0x221,0x224,0x910,0x111}
};
static const unsigned scale_masks[5]={0,0xab5,0,0x6b5,0xb35};
int main(void) {
 unsigned modes=0,phrygian_flats=0;
 for(unsigned seed=0;seed<120;seed++) {
  Music m; music_init_genre(&m,seed,MUSIC_GOTH);
  assert(m.family==1 || m.family==3 || m.family==4);
  assert(music_mode_name(&m)); modes|=1u<<m.family;
  for(int t=0;t<1024;t++) {
   MusicEvent e=music_next(&m); unsigned pc=(e.melody-m.transpose)%12;
   assert(scale_masks[m.family] & (1u<<pc));
   if(t%8==0 || t%8==4) assert(chord_masks[m.family][e.chord] & (1u<<pc));
   assert(chord_masks[m.family][e.chord] & (1u<<((e.bass-m.transpose)%12)));
   if(m.family==3 && pc==10) phrygian_flats++;
  }
 }
 assert(modes==((1u<<1)|(1u<<3)|(1u<<4))); assert(phrygian_flats>0);
 puts("All three goth modes reached; pitches, chords and bass fit each mode; Phrygian B-flat occurs");
 return 0;
}
