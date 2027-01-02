#include <Arduino.h>
#include <M5Cardputer.h>
#include <math.h>
#include <esp_system.h>
#include "player.h"
#include "screen.h"
#ifdef MUSE_PATCH_BENCH
#include "patch_bench.h"
#endif
static uint64_t renderUs;
static uint32_t blocks, worstUs;
static muse_ui::Page page=muse_ui::Player;
static void screen() {
 unsigned position=0;
 for(int i=0;i<menuCount;i++) if(menuGenres[i]==genre) position=i+1;
 const double percent=100.0*RATE/(BUFFER*1000000.0);
 auto &d=M5Cardputer.Display;
 d.startWrite();
 muse_ui::draw(d,page,{music_genre_name(genre),music_generator_name(&music),
     music_mode_name(&music),chosen.lead->name,chosen.bass->name,effectLabel(),
     (unsigned)music_bpm(&music),volume,bassLevel*10,position,(unsigned)menuCount,
     (unsigned long)seed,blocks?percent*renderUs/blocks:0,percent*worstUs,spectrum});
 d.endWrite();
}
void setup() {
#ifdef MUSE_PATCH_BENCH
 Serial.begin(115200);
 runPatchBench();
#endif
 auto cfg=M5.config(); M5Cardputer.begin(cfg,true); M5Cardputer.Display.setRotation(0);
 M5Cardputer.Speaker.begin(); M5Cardputer.Speaker.setVolume(volume);
 seed=esp_random() ^ micros();
 startScore(-1); screen();
}

void loop() {
 static uint32_t lastKeys=0;
 if(millis()-lastKeys>=20) {
  lastKeys=millis(); M5Cardputer.update();
#ifdef MUSE_PATCH_BENCH
  if(Serial.available() && Serial.read()=='?') reportPatchBench();
#endif
  static bool helpDown=false, timingDown=false, spectrumDown=false;
  static uint32_t lastSpectrumScreen=0;
  bool help=M5Cardputer.Keyboard.isKeyPressed('h');
  bool timing=M5Cardputer.Keyboard.isKeyPressed('t');
  bool analyzer=M5Cardputer.Keyboard.isKeyPressed('a');
  if((help && !helpDown) || (timing && !timingDown) || (analyzer && !spectrumDown)) {
    char key=help && !helpDown?'h':timing && !timingDown?'t':'a';
    page=muse_ui::navigate(page,key);
    if(page==muse_ui::Spectrum) {
      memset(spectrum,0,sizeof spectrum);
      spectrumReference=0.f;
      lastSpectrumScreen=millis();
    }
    screen();
  }
  helpDown=help;
  timingDown=timing;
  spectrumDown=analyzer;
  if(page==muse_ui::Spectrum && millis()-lastSpectrumScreen>=120) {
    lastSpectrumScreen=millis();
    auto &d=M5Cardputer.Display;
    d.startWrite();
    muse_ui::drawSpectrumBars(d,spectrum);
    d.endWrite();
  }
  static bool down[sizeof(playerKeys)]={};
  for(unsigned i=0;playerKeys[i];i++) {
   char key=playerKeys[i];
   bool pressed=M5Cardputer.Keyboard.isKeyPressed(key);
   if(pressed && !down[i]) {
    if(strchr("pnsrg",key)) {
     M5Cardputer.Speaker.stop(CHANNEL);
     renderUs=blocks=worstUs=0;
    }
    page=muse_ui::navigate(page,key);
    playerKey(key,esp_random() ^ micros());
    if(key=='1' || key=='2') M5Cardputer.Speaker.setVolume(volume);
    screen();
   }
   down[i]=pressed;
  }
 }
 if(M5Cardputer.Speaker.isPlaying(CHANNEL)>=2) {delay(1);return;}
 uint32_t start=micros();
 renderBlock();
 if(page==muse_ui::Spectrum) analyzeSpectrum(audio[slot]);
 uint32_t elapsed=micros()-start;
 renderUs+=elapsed;
 ++blocks;
 if(elapsed>worstUs) worstUs=elapsed;
 if(M5Cardputer.Speaker.playRaw(audio[slot],BUFFER,RATE,false,1,CHANNEL,false)) slot=(slot+1)%3;
}
