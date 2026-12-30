#pragma once
#include <math.h>
#include <string.h>
#include <stdbool.h>
#include <assert.h>
#ifdef __cplusplus
extern "C" {
#endif
#include "../../compact_c/music.h"
#include "instruments.h"
#include "genre_menu.h"
#include "../generated/balance.h"
#include "effects.h"
#include "playback.h"
#include "drums.h"
#include "drum_sequencer.h"
#include "industrial.h"
#include "film.h"
#include "hip_hop.h"
#include "folk.h"
#include "noise.h"
#include "tape_garden.h"
#ifdef __cplusplus
}
#endif
enum { RATE=48000, BUFFER=2048, BLOCK=256, CHANNEL=0 };
static int16_t audio[3][BUFFER];
static uint8_t spectrum[8];
static float spectrumReference;
static float lead[BLOCK*2],bass[BLOCK*2], leadControls[INSTRUMENT_CONTROLS]={0},bassControls[INSTRUMENT_CONTROLS]={0};
static Garden garden;
static const Playback *plan;
static FilmNotes held;
static NoiseLayer layer;
static bool noisy;
static Steel steel;
static FrameDrum frameDrum;
static Music music; static MusicEvent event; static Effects effects; static Drums drums; static Instruments chosen;
static unsigned tickFrames=12000, offset=12000, slot=0;
static_assert(sizeof(gains)/sizeof(gains[0])>=MUSIC_GENRE_COUNT,"Rebuild instrument levels");
static float leadGain, bassGain;
static unsigned bassLevel=10;
static uint8_t volume=128, genre=0;
static uint32_t seed=0;
#include "hits.h"
static uint8_t padNotes[3];
static bool padGate;
static float padControls[3][INSTRUMENT_CONTROLS], padMix[BLOCK];
static const Instrument *const *padVoices;

static void initPad() {
 memset(padNotes,0,sizeof padNotes);
 padGate=false;
 padVoices=score_patches[3*genre+music.generator]+PAD_SLOT;
 if(!plan->pad_level) return;
 uint32_t state=seed^0x8b71d43u;
 for(unsigned j=0;j<3;j++) {
  padVoices[j]->init();
  instrument_knobs(padVoices[j],&state,padControls[j]);
 }
}

static void renderPad(unsigned n) {
 memset(padMix,0,n*sizeof(float));
 for(unsigned j=0;j<3;j++) {
  padVoices[j]->render((padNotes[j]-60)/120.f,padGate,padControls[j],scratch,n);
  for(unsigned i=0;i<n;i++) padMix[i]+=scratch[2*i];
 }
}
/* In effect mode the patch reads the incoming sample from the buffer. */
static const Instrument *customEffect;
static float effectControls[INSTRUMENT_CONTROLS];
static float applyPatch(float input) {
 float pair[2]={input,input};
 customEffect->render(0,1,effectControls,pair,1);
 return pair[0];
}

static void resetEffects() {
 effects_init(&effects,&plan->effects,seed,music_bpm(&music));
 unsigned route=plan->effects.route;
 customEffect=score_patches[3*genre+music.generator][EFFECT_SLOT];
 if(customEffect) {
  uint32_t state=seed^0xd617af31u;
  customEffect->init();
  instrument_knobs(customEffect,&state,effectControls);
  effects.custom=applyPatch;
 }
 effects_set_levels(&effects,route==ROUTE_LEAD?leadGain:route==ROUTE_BASS?bassGain:1.f,bassGain);
 if(plan->chops && !effects.available) {
  effects.enabled=effects.available=1;
  strcpy(effects.label,"Chop");
 }
 if(plan->tape) effects_tape(&effects,seed,plan->tape_min,plan->tape_max);
}
static void startScore(int generator) {
 memset(spectrum,0,sizeof spectrum);
 spectrumReference=0.f;
 if(generator>=0)music_init_genre_variant(&music,seed,genre,(uint8_t)generator);
 else music_init_genre(&music,seed,genre);
 plan=&performances[genre][music.generator];
 initPad();
 const InstrumentPool *pool=&instrument_pools[plan->pool];
 chosen=instruments_select(plan->pool,seed);
 int pair=plan->pair==-2?music.voice_pair:plan->pair;
 if(pair>=0) { chosen.lead=pool->leads+pair; chosen.bass=pool->basses+pair; }
 const float *levels=gains[plan->pool];
 leadGain=plan->lead_gain?plan->lead_gain:levels[chosen.lead-pool->leads];
 bassGain=plan->bass_gain?plan->bass_gain:levels[3+(chosen.bass-pool->basses)];
 memset(&held,0,sizeof(held));
 memset(&garden,0,sizeof(garden));
 instruments_seed_controls(&chosen,seed,leadControls,bassControls);
 const VoiceRef *swap=instrument_swap(&borrowing[3*genre+music.generator],seed);
 if(swap) {
  const InstrumentPool *source=&instrument_pools[swap->pool];
  uint32_t state=seed^0xcd27d3b1u;
  if(swap->slot<3) {
   chosen.lead=source->leads+swap->slot;
   leadGain=gains[swap->pool][swap->slot];
   instrument_knobs(chosen.lead,&state,leadControls);
  } else {
   chosen.bass=source->basses+(swap->slot-3);
   bassGain=gains[swap->pool][swap->slot];
   instrument_knobs(chosen.bass,&state,bassControls);
  }
 }
 resetEffects();
 drums_init(&drums,seed);
 selectKit(score_patches[3*genre+music.generator],seed);
 if(plan->noise) {noise_init(&layer,plan->noise-1,seed);noisy=true;}
 memset(&steel,0,sizeof(steel)); memset(&frameDrum,0,sizeof(frameDrum)); frameDrum.noise=seed;
 tickFrames=RATE*30u/music_bpm(&music); offset=tickFrames;
 chosen.lead->init(); chosen.bass->init(); slot=0;
}
/* Picking subdivides the current eighth without changing the composition clock.
   The low pedal follows the chord, even when the lead leaves a gap. */
static unsigned pick_note(char stroke, unsigned offset, unsigned frames,
                          unsigned root, float *pitch, bool *on) {
 bool twice=stroke=='g' || stroke=='t' || stroke=='s';
 unsigned half=frames/2;
 bool second=twice && offset>=half;
 unsigned start=second?half:0, end=twice && !second?half:frames;
 bool mute=stroke=='m' || stroke=='g' || (stroke=='s' && !second);
 if(mute || stroke=='6') {
  /* Place the root in E3..Eb4. The string patch transposes down one octave. */
  int note=52+(root+8)%12+(stroke=='6'?6:0);
  *pitch=(note-60)/120.f;
  *on=true;
 }
 unsigned release=start+(end-start)*(mute?48:85)/100;
 *on=*on && stroke!='.' && offset<release;
 return offset<release?release:end;
}

static inline float rack(float input) {
 float mix=plan->effects.mix;
 if(!effects.enabled || mix==0.f) return input;
 float output=effects_process(&effects,input);
 return mix==1.f?output:input+mix*(output-input);
}

static void renderBlock() {
 unsigned done=0;
 const unsigned kit=plan->kit;
 const Groove *groove=plan->groove;
 const Breakbeat *broken=plan->breakbeat;
 const Metal *metal=plan->metal;
 const FramePattern *frame=plan->frame;
 while(done<BUFFER) {
#ifdef MUSE_MIDI
  /* With synthesis skipped these fields indicate only newly triggered drums. */
  drums.kick_amp=drums.snare_amp=drums.hat_amp=frameDrum.skin=steel.ring=0;
#endif
  if(offset==tickFrames) {event=music_next(&music);offset=0;
   if(plan->pad_level && event.tick%8==0) {
    padGate=(plan->pad_bars & (1u<<((event.tick/8)%32)))!=0;
    if(padGate) music_voicing(&music,plan->seventh,padNotes);
   }
   if(frame) {
    tickFrames=folk_frames(music_bpm(&music),frame,event.tick);
    frame_hit(&frameDrum,frame,event.tick);
#ifndef MUSE_MIDI
    unsigned bit=1u<<(event.tick%32);
    if(hits[0].patch && (frame->centre & bit)) {
     drums.kick_amp=1; frameDrum.skin=0;
    }
    if(hits[1].patch && (frame->rim & bit)) {
     drums.snare_amp=1; frameDrum.skin=0;
    }
#endif
   }
   if(plan->noise) noise_tick(&layer,event.tick);
   if(plan->tape) garden_tick(&garden,&event);
   if(plan->hold) film_notes(&held,&event,plan->hold-1);
   if(effects.echo_enabled) effects_tick(&effects,&plan->effects,event.tick,tickFrames);
   if(groove) drums_tick(&drums,groove,event.tick);
  }
  bool gate=offset<tickFrames*4/5;
  unsigned n=BUFFER-done; if(n>BLOCK)n=BLOCK;
  unsigned boundary=gate?tickFrames*4/5:tickFrames; if(n>boundary-offset)n=boundary-offset;
  float pitch=(event.melody-60)/120.0f;
  if(broken) {
   unsigned end=breakbeat_block(&drums,broken,seed,event.tick,offset,tickFrames,&pitch);
   if(n>end-offset)n=end-offset;
  }
  if(metal) {
   unsigned end=industrial_block(&drums,&steel,plan,seed,event.tick,offset,tickFrames);
   if(n>end-offset)n=end-offset;
  }
  if(kit==KIT_PATTERN) {
   unsigned end=pattern_block(&drums,&plan->beat,seed,event.tick,offset,tickFrames);
   if(n>end-offset)n=end-offset;
  }
  const SongSection *part=music.part;
  if(part && part->drums!=DRUMS_FULL) {
   drums.hat_amp=drums.snare_amp=steel.ring=frameDrum.skin=0;
   if(part->drums==DRUMS_OFF) drums.kick_amp=0;
  }
  bool sustain=plan->hold>=2 || plan->tape;
  float dynamics=plan->mix_level*dynamics_gain(&plan->dynamics,event.tick);
  int bassNote=event.bass,bassGate=gate || sustain || event.bass_link;
  if(plan->pulse_bass) {
   unsigned end=music_pulse(&music,event.tick,offset,tickFrames,&bassNote,&bassGate);
   if(n>end-offset)n=end-offset;
  }
  if(part && part->bass==BASS_OFF) bassGate=0;
  bool leadGate=(gate || event.lead_link || plan->hold==2 || plan->tape) && (event.melody_on || event.lead_tie);
  if(part && part->picking) {
   leadGate=event.melody_on;
   unsigned end=pick_note(part->picking[event.tick%8],offset,tickFrames,
                          music_chord_root(&music),&pitch,&leadGate);
   if(n>end-offset)n=end-offset;
  }
#ifdef MUSE_MIDI
  recordNotes(pitch,leadGate,bassNote,bassGate && (event.bass_on || event.bass_tie),dynamics);
#else
  chosen.lead->render(pitch,leadGate,leadControls,lead,n);
  chosen.bass->render((bassNote-60)/120.0f,bassGate && (event.bass_on || event.bass_tie),bassControls,bass,n);
  const unsigned route=plan->effects.route;
  if(customKit) renderHits(n,part);
  if(plan->pad_level) renderPad(n);
  float bass_gain=bassGain*(bassLevel*.1f);
  for(unsigned i=0;i<n;i++) {
   float melody=plan->tape?garden_swell(&garden,lead[2*i]):lead[2*i];
   if(part && part->distortion>1.f) {
    float extra=part->distortion-1.f;
    melody=melody*part->distortion/(1.f+extra*fabsf(melody));
   }
   if(plan->chops)
    melody=sample_chops(&effects,plan->chops,melody,event.tick,offset+i,tickFrames);
   float low=bass[2*i];
   if(route==ROUTE_LEAD) melody=rack(melody);
   if(route==ROUTE_BASS) low=rack(low);
   if(effects.bass_saturation && effects.enabled) {
    float driven=effects_process_bass(&effects,low);
    low=plan->effects.mix==1.f?driven:low+plan->effects.mix*(driven-low);
   }
   float x=melody*leadGain+low*bass_gain;
   if(plan->pad_level) x+=padMix[i]*plan->pad_level;
   float percussion=0;
   if(groove) {
    if(groove->duck) {
     if(hits[0].patch) {
      x*=1.f-.45f*customDuck; customDuck*=.99955f;
     } else x*=drums_duck(&drums);
    }
    percussion=groove->mix*(drums_sample(&drums)+(customKit?hitMix[i]:0.f));
   } else if(broken) percussion=broken->mix*(drums_sample(&drums)+(customKit?hitMix[i]:0.f));
   else if(metal) percussion=industrial_sample(&drums,&steel,metal)+(customKit?metal->mix*hitMix[i]:0.f);
   if(kit==KIT_PATTERN) percussion=.62f*(drums_sample(&drums)+(customKit?hitMix[i]:0.f));
   if(frame) percussion=frame->mix*(frame_sample(&frameDrum)+(customKit?hitMix[i]:0.f));
   x+=route==ROUTE_DRUMS?rack(percussion):percussion;
   if(plan->noise) x=noise_sample(&layer,&effects,x,noisy);
   if(route==ROUTE_MASTER) x=rack(x);
   x*=dynamics;
   if(!isfinite(x))x=0;
   if(x>1)x=1; if(x< -1)x=-1; audio[slot][done+i]=(int16_t)(x*30000);
  }
#endif
  done+=n;offset+=n;
 }
}

/* Eight Goertzel bins over a 512-sample, 4:1 decimated mono buffer.
   This runs once per audio buffer and keeps display analysis bounded. */
static void analyzeSpectrum(const int16_t *samples) {
    static const float coeff[8]={1.99939764f,1.99759091f,1.99036945f,1.96157056f,
                                 1.84775907f,1.41421356f,0.0f,-1.54327720f};
    float levels[8];
    // Track the loudest recent band with one shared gain. The floor
    // keeps very quiet tails from being stretched to full height.
    float reference=fmaxf(.055f,spectrumReference*.985f);
    for(unsigned band=0;band<8;band++) {
        float q1=0.f,q2=0.f;
        const float c=coeff[band];
        for(unsigned i=0;i<BUFFER;i+=4) {
            float q0=(samples[i]/32768.f)+c*q1-q2;
            q2=q1; q1=q0;
        }
        float power=q1*q1+q2*q2-c*q1*q2;
        float amplitude=sqrtf(power>0.f?power:0.f)*(2.f/512.f);
        levels[band]=sqrtf(amplitude);
        reference=fmaxf(reference,levels[band]);
    }
    spectrumReference=reference;
    const float scale=255.f/reference;
    for(unsigned band=0;band<8;band++) {
        unsigned target=(unsigned)fminf(255.f,levels[band]*scale);
        unsigned current=spectrum[band];
        if(target>current) current+=(target-current+1)/2;
        else if(current>target) current-=(current-target+4)/5;
        spectrum[band]=(uint8_t)current;
    }
}

/* Common controls. Each platform supplies fresh entropy on song changes. */
static const char playerKeys[]="1234pnsrge";
enum { menuCount=sizeof(menuGenres)/sizeof(menuGenres[0]) };

static const char *effectLabel(void) {
    return plan->noise ? (noisy ? "Noise" : "Clear") : effects_name(&effects);
}

static void playerKey(char key,uint32_t fresh) {
    switch(key) {
    case '1': volume=volume>=8?volume-8:0; return;
    case '2': volume=volume<=247?volume+8:255; return;
    case '3': if(bassLevel) --bassLevel; return;
    case '4': if(bassLevel<15) ++bassLevel; return;
    case 'e':
        if(plan->noise) noisy=!noisy;
        else if(effects.available) {
            if(effects.enabled) effects.enabled=0;
            else resetEffects();
            drums_init(&drums,seed);
            selectKit(score_patches[3*genre+music.generator],seed);
        }
        return;
    case 'g': startScore((music.generator+1)%3); return;
    case 'r': {
        unsigned choice=fresh%(3u*menuCount);
        genre=menuGenres[choice/3];
        seed=fresh==seed?fresh+1:fresh;
        startScore(choice%3);
        return;
    }
    case 'p':
    case 'n':
        for(int i=0;i<menuCount;i++) if(menuGenres[i]==genre) {
            genre=menuGenres[(i+menuCount+(key=='n'?1:-1))%menuCount];
            break;
        }
        break;
    case 's': break;
    default: return;
    }
    seed=fresh==seed?fresh+1:fresh;
    startScore(key=='s'?music.generator:-1);
}
