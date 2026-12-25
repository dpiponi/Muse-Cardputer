#include "music.h"
#include <assert.h>
#include <stdio.h>
static const unsigned masks[8][5]={
 {0x211,0x221,0x224,0x910,0x091}, {0x211,0x884,0x224,0x890,0x091},
 {0x091,0x211,0x221,0x884,0x890}, {0x211,0x424,0x224,0x484,0x091},
 {0x211,0x221,0x224,0x910,0x111}, {0x211,0x884,0x244,0x890,0x091},
 {0x212,0x884,0x244,0x890,0x844}, {0x221,0x884,0x091,0x890,0x224}
};
int main(void) {
 Music a,b; music_init(&a,83); music_init(&b,83); unsigned chords=0,sections=0,off=0;
 for(unsigned i=0;i<200000;i++) {
  MusicEvent x=music_next(&a),y=music_next(&b);
  assert(x.tick==i && x.tick==y.tick && x.chord==y.chord && x.section==y.section && x.melody==y.melody && x.bass==y.bass && x.melody_on==y.melody_on && x.bass_on==y.bass_on);
  assert(x.chord<5 && x.section<3 && x.melody-a.transpose>=53 && x.melody-a.transpose<=84 && x.bass-a.transpose>=38 && x.bass-a.transpose<=60);
  if(i%8==0 || i%8==4) assert(masks[a.family][x.chord] & (1u<<((x.melody-a.transpose)%12)));
  chords|=1u<<x.chord; sections|=1u<<x.section; off+=!x.melody_on;
 }
 assert(chords==31 && sections==7 && off>0);
 printf("200000 events: deterministic, in range, strong beats match harmony; all chords and sections reached\n");
 return 0;
}
