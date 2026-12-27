#include "music.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
static int has_legacy_variants(unsigned genre) {
 return genre==MUSIC_SYNTHWAVE || genre==MUSIC_GOTH || genre==MUSIC_DARKSYNTH ||
        genre==MUSIC_AMBIENT || genre==MUSIC_BERLIN_SCHOOL || genre==MUSIC_CHIPTUNE ||
        genre==MUSIC_POST_PUNK || genre==MUSIC_SPACE_ROCK || genre==MUSIC_BAROQUE ||
        genre==MUSIC_TRANCE || genre==MUSIC_POP || genre==MUSIC_IDM || genre==MUSIC_FILM ||
        genre==MUSIC_MINIMAL || genre==MUSIC_INDUSTRIAL || genre==MUSIC_EXPERIMENTAL ||
        genre==MUSIC_FOLK || genre==MUSIC_NOISE || genre==MUSIC_SEVENTIES || genre==MUSIC_HIP_HOP ||
        genre==MUSIC_GOTH;
}
static int changed(MusicEvent a,MusicEvent b) {
 return a.chord!=b.chord || a.melody_on!=b.melody_on || (a.melody_on && a.melody!=b.melody) || a.bass_on!=b.bass_on || (a.bass_on && a.bass!=b.bass);
}
static void check_destinations(void) {
 /* Allowed successors of each chord in the drive model. */
 const unsigned legal[]={0x16,0x1c,0x1a,0x03,0x0f};
 unsigned first_moves=0;
 for(unsigned seed=0;seed<128;seed++) {
  Music m;
  music_init_genre_variant(&m,seed,MUSIC_FILM,0);
  unsigned prev=0;
  for(unsigned t=0;t<=512;t++) {
   MusicEvent e=music_next(&m);
   if(t%8) continue;
   if(t) assert(legal[prev] & (1u<<e.chord));
   if(t%64==0) assert(e.chord==0);
   if(t%64==32) assert(e.chord==4);
   if(t%64==56) assert(e.chord==3);
   if(t==8) first_moves |= 1u<<e.chord;
   prev=e.chord;
  }
  music_init_genre_variant(&m,seed,MUSIC_FILM,1);
  for(unsigned t=0;t<128;t++) {
   MusicEvent e=music_next(&m);
   if(t%64>=32 && t%64<48) assert(e.chord==2);
  }
 }
 assert(first_moves==legal[0]);
 puts("All three opening moves reach the required chords across phrase boundaries");
}
static void check_rules(void) {
 unsigned repeats=0, moves=0, steps=0;
 for(unsigned seed=0;seed<100;seed++) {
  Music soft,hard;
  music_init_genre_variant(&soft,seed,MUSIC_FILM,1);
  music_init_genre_variant(&hard,seed,MUSIC_GOTH,1);
  int previous=-1, chord=-1;
  for(unsigned t=0;t<256;t++) {
   MusicEvent a=music_next(&soft), b=music_next(&hard);
   if(t%8==0) {
    assert(chord!=b.chord);
    chord=b.chord;
    previous=-1;
   }
   if(!a.melody_on) continue;
   if(previous>=0) {
    int jump=a.melody-previous;
    moves++;
    if(!jump) repeats++;
    else if(jump>=-2 && jump<=2) steps++;
   }
   previous=a.melody;
  }
 }
 assert(repeats>0 && repeats<moves/4 && steps>moves/2);
 printf("Far beacon: %u steps and %u repeats in %u moves; Shadow melody never repeats chords\n",steps,repeats,moves);
}
int main(void) {
 check_rules();
 check_destinations();
 for(unsigned genre=0;genre<MUSIC_GENRE_COUNT;genre++) {
  Music variants[3], repeats[3]; MusicEvent scores[3][256]; unsigned seen=0;
  for(unsigned seed=0;seed<300;seed++) {Music m;music_init_genre(&m,seed,genre);assert(m.generator<3);seen|=1u<<m.generator;}
  assert(seen==7);
  for(unsigned gen=0;gen<3;gen++) {
   music_init_genre_variant(&variants[gen],29,genre,gen);music_init_genre_variant(&repeats[gen],29,genre,gen);
   assert(variants[gen].generator==gen && strlen(music_generator_name(&variants[gen]))>0);
   if(gen && has_legacy_variants(genre)) {
            if(genre==MUSIC_AMBIENT) {
             assert(variants[0].family==5 && variants[gen].family==1); /* Dorian vs natural minor for seed 29. */
            } else assert(variants[gen].family==variants[0].family);
            if(genre==MUSIC_SYNTHWAVE) {
             assert(variants[0].bpm>=84 && variants[0].bpm<=98);
             if(gen==1) assert(variants[gen].bpm>=100 && variants[gen].bpm<=112);
             else assert(variants[gen].bpm>=113 && variants[gen].bpm<=124);
            } else if(genre==MUSIC_BERLIN_SCHOOL) {
             assert(variants[0].bpm>=72 && variants[0].bpm<=88);
             if(gen==1) assert(variants[gen].bpm>=94 && variants[gen].bpm<=108);
             else assert(variants[gen].bpm>=112 && variants[gen].bpm<=126);
            } else if(genre==MUSIC_DARKSYNTH) {
             assert(variants[0].bpm>=134 && variants[0].bpm<=152);
             if(gen==1) assert(variants[gen].bpm>=102 && variants[gen].bpm<=119);
             else assert(variants[gen].bpm>=120 && variants[gen].bpm<=137);
            } else if(genre==MUSIC_HIP_HOP) {
             assert(variants[0].bpm>=72 && variants[0].bpm<=84);
             if(gen==1) assert(variants[gen].bpm>=136 && variants[gen].bpm<=144);
             else assert(variants[gen].bpm>=82 && variants[gen].bpm<=96);
            } else if(genre==MUSIC_SEVENTIES) {
             if(gen==1) assert(variants[gen].bpm>=118 && variants[gen].bpm<=132);
             else assert(variants[gen].bpm>=72 && variants[gen].bpm<=90);
            } else assert(variants[gen].bpm==variants[0].bpm);
            assert(strcmp(music_generator_name(&variants[gen]),music_generator_name(&variants[0]))!=0);}
   unsigned active=0;
   for(unsigned t=0;t<256;t++) {
    scores[gen][t]=music_next(&variants[gen]);MusicEvent same=music_next(&repeats[gen]);
    assert(!changed(scores[gen][t],same));assert(scores[gen][t].tick==t);active+=scores[gen][t].melody_on;
   }
   assert(active>0);
  }
  for(unsigned a=0;a<3;a++)for(unsigned b=a+1;b<3;b++) {
   unsigned differences=0;for(unsigned t=0;t<256;t++)differences+=changed(scores[a][t],scores[b][t]);
   if(differences<10) {fprintf(stderr,"genre %u generators %u/%u differ at only %u ticks\n",genre,a,b,differences);return 1;}
  }
  printf("%s: all three seeded generators are reproducible and generate distinct arrangements\n",music_genre_name(genre));
 }
 /* Berlin Evolving cell: both the original bass and E(3,8) must occur,
    repeat for the same seed, and be reflected in the played events. */
 unsigned rhythms=0;
 for(unsigned seed=0;seed<128;seed++) {
  Music a,b; music_init_genre_variant(&a,seed,MUSIC_BERLIN_SCHOOL,1); music_init_genre_variant(&b,seed,MUSIC_BERLIN_SCHOOL,1);
  assert(a.bass_mask==b.bass_mask);
  assert(a.bass_mask==0xaau || a.bass_mask==0x49u);
  rhythms |= a.bass_mask==0xaa ? 1u : 2u;
  for(unsigned step=0;step<8;step++) {
   MusicEvent event=music_next(&a);
   assert(event.bass_on == !!(a.bass_mask & (1u<<step)));
  }
 }
 assert(rhythms==3);
 puts("Euclidean and original rhythms both play and repeat with their seeds");
 return 0;
}
