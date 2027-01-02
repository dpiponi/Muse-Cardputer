#include "music.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
static const unsigned scales[8]={0xbb5,0xab5,0xab5,0x6b5,0xb35,0xad5,0xad6,0xab5};
static const unsigned chords[8][5]={
 {0x211,0x221,0x224,0x910,0x091}, {0x211,0x884,0x224,0x890,0x091},
 {0x091,0x211,0x221,0x884,0x890}, {0x211,0x424,0x224,0x484,0x091},
 {0x211,0x221,0x224,0x910,0x111}, {0x211,0x884,0x244,0x890,0x091},
 {0x212,0x884,0x244,0x890,0x844}, {0x221,0x884,0x091,0x890,0x224}
};
static int has_three_modes(unsigned genre) {
 return genre==MUSIC_SYNTHWAVE || genre==MUSIC_GOTH || genre==MUSIC_DARKSYNTH ||
        genre==MUSIC_BERLIN_SCHOOL || genre==MUSIC_CHIPTUNE || genre==MUSIC_POST_PUNK ||
        genre==MUSIC_SPACE_ROCK || genre==MUSIC_BAROQUE || genre==MUSIC_TRANCE ||
        genre==MUSIC_POP || genre==MUSIC_IDM || genre==MUSIC_MINIMAL ||
        genre==MUSIC_INDUSTRIAL || genre==MUSIC_EXPERIMENTAL || genre==MUSIC_FOLK ||
        genre==MUSIC_NOISE || genre==MUSIC_SEVENTIES || genre==MUSIC_HIP_HOP ||
        genre==MUSIC_GOTH;
}
static void check_voicings(void) {
 for(int family=0;family<8;family++) for(int shift=-6;shift<=5;shift++) {
  Music m={0}; m.family=family; m.transpose=shift;
  for(int seventh=0;seventh<2;seventh++) {
   uint8_t notes[3]={0};
   for(int chord=0;chord<5;chord++) {
    m.chord=chord;
    music_voicing(&m,seventh,notes);
    assert(notes[0]>=48 && notes[0]<notes[1] && notes[1]<notes[2] && notes[2]<=72);
    unsigned mask=0,root=(music_chord_root(&m)-shift)%12;
    for(int i=0;i<3;i++) mask|=1u<<((notes[i]-shift)%12);
    assert(__builtin_popcount(mask)==3 && (mask & (1u<<root)));
    if(!seventh) assert(mask==chords[family][chord]);
    else {
     assert(__builtin_popcount(mask & chords[family][chord])==2);
     assert(mask & ((1u<<((root+10)%12)) | (1u<<((root+11)%12))));
    }
   }
  }
 }
}
int main(void) {
 check_voicings();
 for(unsigned genre=0;genre<MUSIC_GENRE_COUNT;genre++) {
  unsigned seen=0;
  for(unsigned seed=0;seed<60;seed++) for(unsigned generator=0;generator<3;generator++) {
   Music m; music_init_genre_variant(&m,seed,genre,generator); assert(m.family<8);
   assert(music_mode_name(&m) && strlen(music_mode_name(&m))); seen|=1u<<m.family;
   int last_bass=0, high=0;
   unsigned delayed[8]={0};
   int previous=-1;
   unsigned root=0;
   for(unsigned t=0;t<512;t++) {
    MusicEvent e=music_next(&m); unsigned note=(e.melody-m.transpose)%12;
    if(music_uses_permutation_rows(&m)) continue;
    assert(scales[m.family] & (1u<<note));
    if((t%8==0 || t%8==4) && !e.lead_tie)
     assert(chords[m.family][e.chord] & (1u<<note));
    if(genre==MUSIC_BAROQUE && generator==2)
     assert(chords[m.family][e.chord] & (1u<<note));
    if(genre==MUSIC_POST_PUNK && generator==1) {
     assert(scales[m.family] & (1u<<((e.bass-m.transpose)%12)));
     if(t%16==0) high=e.bass;
     if(t%16==8) assert(high-e.bass==12);
     if(t%16>0 && t%16<=8) {
      assert(e.bass_on && last_bass>=e.bass && last_bass-e.bass<=2);
     }
     last_bass=e.bass;
    }
    if(music_is_octave_canon(&m)) {
     assert(e.bass_on==(delayed[t%8]!=0));
     if(e.bass_on) assert(e.bass+12==delayed[t%8]);
     delayed[t%8]=e.melody_on?e.melody:0;
    } else if(genre!=MUSIC_POST_PUNK || generator!=1 || t%4==0)
     assert(chords[m.family][e.chord] & (1u<<((e.bass-m.transpose)%12)));
    unsigned harmony_cycle=m.chord_bars>2 ? 64u*m.chord_bars : 64u;
    if(t%harmony_cycle==0) assert(e.chord==0);
    if(t%8==0) { root=music_chord_root(&m)%12; previous=-1; }
    unsigned bar=t/8%8;
    int middle=bar==3 && (genre==MUSIC_FILM || (genre==MUSIC_GOTH && generator==0)
                          || (genre==MUSIC_BAROQUE && generator==2));
    int fluent=(genre==MUSIC_FILM && generator==1) ||
               ((genre==MUSIC_SYNTHWAVE || genre==MUSIC_AMBIENT || genre==MUSIC_BAROQUE) && generator==0);
    if(has_three_modes(genre) && (middle || bar==7 || fluent || (genre==MUSIC_GOTH && generator==0))) {
     if(e.melody_on) {
      if(previous>=0) {
       assert(fluent || previous!=e.melody);
       assert(abs(previous-e.melody)<=(fluent?5:7));
      }
      previous=e.melody;
     }
     if(t%8==7 && (middle || bar==7)) {
      assert(previous>=0);
      unsigned interval=(previous+12-root)%12;
      if(bar==7) assert(interval==0);
      else if(genre==MUSIC_GOTH || (genre==MUSIC_FILM && generator==1))
       assert(interval==3 || interval==4);
      else assert(interval>=6 && interval<=8);
     }
    }
   }
  }
  if(genre==MUSIC_AMBIENT) assert(__builtin_popcount(seen)==5); /* Night Ferry adds major and Mixolydian. */
  else if(genre==MUSIC_FILM) assert(seen==0x9e); /* minor, major, Phrygian, harmonic minor, Lydian */
  else if(has_three_modes(genre)) assert(__builtin_popcount(seen)==3);
  printf("%s: all generators and modes match harmony and start sections on tonic\n",music_genre_name(genre));
 }
 return 0;
}
