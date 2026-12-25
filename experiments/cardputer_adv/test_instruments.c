#include "src/instruments.h"
#include "../compact_c/music.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
int main(void) {
 float buffer[512];
 for(unsigned score=0;score<MUSIC_GENRE_COUNT*3;score++) {
  const Borrowing *list=&borrowing[score];
  unsigned seen=0,originals=0;
  for(unsigned seed=0;seed<1024;seed++) {
   const VoiceRef *ref=instrument_swap(list,seed);
   assert(ref==instrument_swap(list,seed));
   if(!ref) { originals++; continue; }
   assert(ref->pool<instrument_pool_count && ref->slot<6);
   seen|=1u<<(ref-list->options);
  }
  assert(seen==(1u<<list->count)-1);
  assert(list->count ? originals>300 && originals<520 : originals==1024);
 }
 assert(instrument_pool_count>=MUSIC_GENRE_COUNT);
 for(size_t genre=0;genre<instrument_pool_count;genre++) {
  const InstrumentPool *pool=&instrument_pools[genre];
  assert(pool->lead_count==3 && pool->bass_count==3);
  unsigned lead_seen=0,bass_seen=0,pair_seen=0;
  for(unsigned seed=0;seed<200;seed++) {
   Instruments a=instruments_select(genre,seed), b=instruments_select(genre,seed);
   assert(a.lead==b.lead && a.bass==b.bass);
   unsigned li=(unsigned)(a.lead-pool->leads), bi=(unsigned)(a.bass-pool->basses);
   assert(li<pool->lead_count && bi<pool->bass_count);
   lead_seen|=1u<<li;bass_seen|=1u<<bi;pair_seen|=1u<<(li*3+bi);
   float lc[INSTRUMENT_CONTROLS]={0},bc[INSTRUMENT_CONTROLS]={0},lc2[INSTRUMENT_CONTROLS]={0},bc2[INSTRUMENT_CONTROLS]={0};
   instruments_seed_controls(&a,seed,lc,bc);instruments_seed_controls(&b,seed,lc2,bc2);
   for(unsigned i=0;i<a.lead->count;i++) assert(lc[i]==lc2[i] && lc[i]>=a.lead->controls[i].minimum && lc[i]<=a.lead->controls[i].maximum);
   for(unsigned i=0;i<a.bass->count;i++) assert(bc[i]==bc2[i] && bc[i]>=a.bass->controls[i].minimum && bc[i]<=a.bass->controls[i].maximum);
  }
  assert(lead_seen==7 && bass_seen==7 && __builtin_popcount(pair_seen)>=6);
  for(int voice=0;voice<2;voice++) {
   const Instrument *list=voice?pool->basses:pool->leads;
   for(unsigned patch=0;patch<3;patch++) {
    const Instrument *v=&list[patch];assert(v->count<=INSTRUMENT_CONTROLS && strlen(v->name)>0);
    /* Re-selecting a patch must reset oscillator, filter and envelope state. */
    float defaults[INSTRUMENT_CONTROLS],first[512];
    for(unsigned i=0;i<v->count;i++)defaults[i]=v->controls[i].initial;
    v->init();v->render(voice ? -0.1f : 0.075f,1,defaults,first,256);
    for(int j=0;j<20;j++)v->render(voice ? -0.1f : 0.075f,1,defaults,buffer,256);
    v->init();v->render(voice ? -0.1f : 0.075f,1,defaults,buffer,256);
    if(memcmp(first,buffer,sizeof(first))!=0) {fprintf(stderr,"%s does not reset identically\n",v->name);return 3;}
    for(int endpoint=0;endpoint<2;endpoint++) {
     float controls[INSTRUMENT_CONTROLS];for(unsigned i=0;i<v->count;i++)controls[i]=endpoint?v->controls[i].maximum:v->controls[i].minimum;
     float peak=0;v->init();
     for(int n=0;n<188;n++) {
      v->render(voice ? -0.1f : 0.075f,1,controls,buffer,256);
      for(int i=0;i<512;i++) {assert(isfinite(buffer[i]));float x=fabsf(buffer[i]);if(x>peak)peak=x;}
     }
     if(peak<0.00001f || peak>10) {fprintf(stderr,"%s voice %d peak %f\n",v->name,voice,peak);return 2;}
    }
   }
  }
  printf("genre %zu: all six patches audible and stable; %d pairings reached\n",genre,__builtin_popcount(pair_seen));
 }
 return 0;
}
