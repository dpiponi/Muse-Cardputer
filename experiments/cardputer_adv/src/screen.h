#pragma once
#include <cstdio>
#include <cstdint>
#include <cstring>
#define MUSE_VERSION "1.4.0"

namespace muse_ui {
enum Page { Player, Help, Timing, Spectrum };
struct Info {
    const char *genre, *generator, *mode, *lead, *bass, *fx;
    unsigned bpm, volume, bassPercent, position, count;
    unsigned long seed;
    double average, peak;
    const uint8_t *spectrum;
};

inline Page navigate(Page page, char key) {
    if (key=='h') return page==Help ? Player : Help;
    if (key=='t') return page==Timing ? Player : Timing;
    if (key=='a') return page==Spectrum ? Player : Spectrum;
    return Player;
}

// Fixed 6x8 cells, no framebuffer or heap allocation on refresh.
template<class Display>
void drawSpectrumBars(Display &d, const uint8_t *spectrum) {
    const unsigned panel=0x10E8, mint=0x37B6;
    constexpr int top=45, bottom=115, height=bottom-top;
    for(unsigned i=0;i<8;i++) {
        int x=12+(int)i*27;
        int h=spectrum?(spectrum[i]*height+127)/255:0;
        if(h<height) d.fillRect(x,top,16,height-h,panel);
        if(h>0) d.fillRect(x,bottom-h,16,h,mint);
    }
}

template<class Display>
void draw(Display &d, Page page, const Info &s) {
    const unsigned navy=0x0864, panel=0x10E8, mint=0x37B6, ivory=0xFF99,
                   coral=0xFAEA, muted=0xADDB;
    d.fillScreen(navy);
    auto text = [&](int x,int y,unsigned color,const char *str,int scale=1) {
        d.setTextSize(scale);
        d.setTextColor(color);
        d.setCursor(x,y);
        d.print(str);
    };
    char line[64];
    const int heights[]={5,10,15,9,6,11};
    for(int i=0;i<6;i++) d.fillRect(6+i*4,19-heights[i],3,heights[i],mint);
    text(34,4,ivory,"MUSE",2);
    text(90,10,muted,"v" MUSE_VERSION);
    d.fillRoundRect(176,3,59,17,4,coral);
    text(184,8,navy,page==Player?"H  HELP":page==Help?"H  BACK":page==Timing?"T  BACK":"A  BACK");
    d.fillRect(0,23,240,1,panel);
    if(page==Help) {
        const char *keys[]={"P / N","G","R","S","1 / 2","3 / 4","E","T / A"};
        const char *actions[]={"Previous / next genre","Next generator, same seed",
            "Random genre and track","New seed, same generator",
            "Volume down / up","Bass down / up","Toggle effects or noise","Render load / spectrum"};
        for(int i=0;i<8;i++) {
            text(7,29+13*i,mint,keys[i]);
            text(56,29+13*i,ivory,actions[i]);
        }
        return;
    }
    if(page==Timing) {
        text(6,31,mint,"AUDIO RENDER LOAD");
        snprintf(line,sizeof line,"Average %.1f%%",s.average);
        text(6,50,ivory,line,2);
        snprintf(line,sizeof line,"Peak %.1f%%",s.peak);
        text(6,74,coral,line,2);
        text(6,102,muted,"100% = one audio buffer duration");
        text(6,117,muted,"Resets on a score change");
        return;
    }
    if(page==Spectrum) {
        static const char *labels[]={"47","94","188","375","750","1.5k","3k","4.7k"};
        text(6,31,mint,"OUTPUT SPECTRUM");
        d.fillRoundRect(4,42,232,77,4,panel);
        drawSpectrumBars(d,s.spectrum);
        for(unsigned i=0;i<8;i++) text(12+(int)i*27,120,ivory,labels[i]);
        return;
    }
    snprintf(line,sizeof line,"%02u/%02u  %.22s",s.position,s.count,s.genre);
    text(6,29,mint,line);
    snprintf(line,sizeof line,"%u BPM",s.bpm);
    text(232-6*strlen(line),29,ivory,line);
    text(6,42,ivory,s.generator,strlen(s.generator)<=19?2:1);
    snprintf(line,sizeof line,"%.18s",s.mode?s.mode:"");
    text(6,63,muted,line);
    snprintf(line,sizeof line,"Seed %lu",s.seed);
    text(233-6*strlen(line),63,muted,line);
    d.fillRoundRect(4,76,232,30,4,panel);
    text(9,81,mint,"LEAD");
    text(9,94,mint,"BASS");
    text(43,81,ivory,s.lead);
    text(43,94,ivory,s.bass);
    snprintf(line,sizeof line,"FX  %.32s",s.fx);
    text(6,110,mint,line);
    snprintf(line,sizeof line,"VOL %3u%%   BASS %3u%%", (s.volume*100+127)/255,s.bassPercent);
    text(6,123,ivory,line);
    d.fillRoundRect(139,119,97,16,4,coral);
    text(148,123,navy,"TRY R  RANDOM");
}
}
