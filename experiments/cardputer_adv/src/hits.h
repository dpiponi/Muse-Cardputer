#pragma once
/* One monophonic voice per drum. Share a scratch buffer across all hits. */
typedef struct {
 const Instrument *patch;
 float controls[INSTRUMENT_CONTROLS], velocity;
 unsigned age;
} PatchHit;
static PatchHit hits[HIT_SLOTS];
static bool customKit;
static float customDuck;
static float hitMix[BLOCK], scratch[2*BLOCK];

static void selectKit(const Instrument *const *kit,uint32_t songSeed) {
 customKit=false; customDuck=0;
 memset(hits,0,sizeof hits);
 for(unsigned j=0;j<HIT_SLOTS;j++) if(kit[j]) {
  customKit=true;
  hits[j].patch=kit[j];
  uint32_t state=songSeed^(0x8235ab07u*(j+1));
  instrument_knobs(kit[j],&state,hits[j].controls);
 }
}

static void renderHits(unsigned frames,const SongSection *section) {

 float *level[]={&drums.kick_amp,&drums.snare_amp,&drums.hat_amp,&steel.ring};
 memset(hitMix,0,frames*sizeof(float));
 for(unsigned j=0;j<HIT_SLOTS;j++) {
  PatchHit *h=&hits[j];
  if(!h->patch) continue;
  if(section && (section->drums==DRUMS_OFF || ((j || plan->frame) && section->drums==DRUMS_KICK)))
   { h->velocity=0; if(!j) customDuck=0; }
  /* Each scheduler sets the native level exactly at a hit, including
     substeps. Consuming it below prevents a second trigger next block. */
  if(*level[j]>0) {
   h->patch->init();
   h->age=0;
   h->velocity=*level[j];
   if(!j) customDuck=h->velocity;
  }
  *level[j]=0; /* suppress the built-in voice */
  unsigned done=0;
  while(h->velocity>0 && done<frames) {
   bool gate=h->age<256;
   unsigned n=(gate?256:24000)-h->age;
   if(n>frames-done)n=frames-done;
   h->patch->render(0,gate,h->controls,scratch,n);
   for(unsigned i=0;i<n;i++,h->age++) {
    float fade=h->age<23744?1.f:(24000-h->age)/256.f;
    hitMix[done+i]+=scratch[2*i]*h->velocity*fade;
   }
   done+=n;
   if(h->age==24000) h->velocity=0;
  }
 }
}
