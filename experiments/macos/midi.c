#include <stdbool.h>
/* A separate instance of the shared sequencer leaves live playback alone. */
#include <AudioToolbox/AudioToolbox.h>
#include <stdio.h>
#include <stdlib.h>
#include <strings.h>
#define MUSE_MIDI
static void recordNotes(float pitch, bool high, int low, bool bassOn, float dynamics);
#include "player.h"

/* Zero-based General MIDI programs. Patch names remain on Logic's tracks.
   The last two fields describe guitar voicings inside Moodler patches. */
typedef struct { const char *name; int program, shift, interval; } Voice;
static const Voice palette[]={
 {"Choir Ah",52},{"LF Choir Ah",52},
 {"Cathedral alto",52},{"Cathedral tenor",52},
 {"Ion wind",89},{"Amber cell",80},{"Clock divider",38},{"Rotor strings",81},
 {"Round wound",33},{"Plastic keys",80},
 {"FM Electric Piano",5},{"FM Aperture Brass",62},{"FM Alloy Bass",39},
 {"FM Bell Glass",14},{"FM Rosewood",12},
 {"Late brass",62},{"Tape piano",4},{"Prism pluck",98},
 {"Liquid string",29},{"Probe pulse",80},
 {"Acid rubber",81},{"Bullhorn",30,-12,7},
 {"Cipher cimbalom",15},{"Bureau bass clarinet",71},
 {"Harbour organ",16},{"Small hours steel",27,0,7},{"Deep water bass",35},
 {"Harpsichord",6},{"Reed organ",20},{"Canon reed",71},{"Reed bass",70},
 {"Pluck bass",45},{"Pipe organ",19},{"Pedal pipes",19},{"Signal brass",61},
 {"Bowed accents",42},{"Low strings",43},{"Bowed fifth",42},{"Warm strings",48},
 {"Slow strings",49},{"Wire strings",24},{"Village reed",68},{"Tabor pipe",74},
 {"Archive flute",73},{"Horizon flute",73},{"Cosmic flute",73},
 {"Scoop stack",30,-12,7},{"Razor stack",30,-12},{"Copper wah",29,-12,12},
 {"Steel fifth",30,-12,7},{"Night guitar",29},{"Chrome string",27},
 {"Goth electric lead",29},{"Goth shimmer",27},{"Thorn voice",54},
 {"Goth driving bass",34},{"Picked bass",34},{"Rough bass",33},
 {"Felt bass",32},{"Soft bells",10},{"Halo chime",14},{"Crypt bell",14},
 {"Glass sequence",98},{"Glass arp",98},{"Glass lead",98},{"Crystal gate",10},
 {"Bent keys",4},{"Polysynth brass",62},{"Riot brass",62,0,7},{"Alloy stab",63},
 {"Dub fifth",18,0,7},{"Square lead",80},{"Cold pulse",80},{"Shadow pulse",80},
 {"Octave pulse",80},{"Hollow pulse",80},{"Saw teeth",81},{"Rail sweep",81},
 {"Worn ribbon",89},{"Seed pods",12},{"Soft sub",38},{"Falling sub",38},
 {"Piston",39},{"Reactor",39},{"Iron pulse",39},{"Rubber pulse",39},
 {"Square recoil",39},{"Dark pulse",39},{"Pulse bass",39},{"Sequencer bass",39},
 {"Night siren",89},{"Pure drone",89},{"Round chip",38},{"Dust pedal",38}
};
static Voice voice(const char *name,int bass) {
    for(unsigned i=0;i<sizeof palette/sizeof *palette;i++)
        if(!strcmp(name,palette[i].name)) return palette[i];
    return (Voice){name,bass?38:81,0,0};
}

static MusicTrack tracks[5];
static Voice voices[2];
static int active[2], velocity[2];
static double padStart[128];
static void updatePad(double time, bool on);
static double began[2], limit;
static OSStatus errorCode;
static unsigned marker;
static void status(OSStatus code) { if(code && !errorCode) errorCode=code; }

static void label(int track,double when,int kind,const char *text) {
    size_t len=strlen(text);
    MIDIMetaEvent *e=calloc(1,sizeof(*e)+len);
    if(!e) { errorCode=-1; return; }
    e->metaEventType=kind;
    e->dataLength=(UInt32)len;
    memcpy(e->data,text,len);
    status(MusicTrackNewMetaEvent(tracks[track],when,e));
    free(e);
}
static void note(int tr,double time,double duration,int key,int vel) {
    if(key<0 || key>127 || duration<=0) return;
    MIDINoteMessage msg={tr==3?9:tr-1,key,vel,0,duration};
    status(MusicTrackNewMIDINoteEvent(tracks[tr],time,&msg));
}
/* Common tones stay down across a chord change, just as on the synth. */
static void updatePad(double time,bool on) {
    for(int key=48;key<=72;key++) {
        bool held=on && (key==padNotes[0] || key==padNotes[1] || key==padNotes[2]);
        if(held && padStart[key]<0) padStart[key]=time;
        if(!held && padStart[key]>=0) {
            note(4,padStart[key],time-padStart[key],key,60);
            padStart[key]=-1;
        }
    }
}
static void change(int i,double time,int next,int vel) {
    if(active[i]==next) return;
    if(active[i]>=0) {
        int key=active[i]+voices[i].shift;
        note(i+1,began[i],time-began[i],key,velocity[i]);
        if(voices[i].interval)
            note(i+1,began[i],time-began[i],key+voices[i].interval,velocity[i]*3/4);
    }
    active[i]=next;
    began[i]=time;
    velocity[i]=vel;
}
static void sectionMarker(double time) {
    char text[64];
    const char *s=music.form;
    if(!music.layout->count_attacks) {
        snprintf(text,sizeof text,"Section %c",s[marker]);
    } else {
        for(unsigned i=0;i<marker;i++) {
            const char *next=strstr(s," / ");
            if(!next) return;
            s=next+3;
        }
        const char *end=strstr(s," / ");
        snprintf(text,sizeof text,"%.*s",end?(int)(end-s):(int)strlen(s),s);
    }
    label(0,time,6,text);
    marker++;
}
static void recordNotes(float pitch,bool high,int low,bool bassOn,float dynamics) {
    /* Anchor each quarter to the grid, including uneven folk eighths. */
    unsigned quarter=2*(1440000u/music.bpm);
    double time=event.tick/2 + (offset+(event.tick%2?quarter-tickFrames:0))/(double)quarter;
    if(time>=limit) return;
    if(!offset && !(event.tick%8) && music.layout && !music.part_bar) {
        if((event.tick/8)%music.layout->bars==0) marker=0;
        sectionMarker(time);
    }
    if(!offset && event.tick%8==0 && plan->pad_level) updatePad(time,padGate);
    int vel=(int)fminf(125,100*dynamics);
    change(0,time,high?(int)lroundf(60+120*pitch):-1,vel);
    change(1,time,bassOn?low:-1,vel*9/10);
    double len=fmin(.08,limit-time);
    if(drums.kick_amp) note(3,time,len,36,110*drums.kick_amp);
    if(drums.snare_amp) note(3,time,len,38,109*drums.snare_amp);
    if(drums.hat_amp) note(3,time,len,42,fminf(122,35+480*drums.hat_amp));
    if(steel.ring) note(3,time,len,56,45+400*steel.ring);
    if(frameDrum.skin) note(3,time,len,frameDrum.skin>.1f?37:41,96);
}

static int saveSequence(MusicSequence seq,const char *path) {
    CFDataRef bytes=NULL;
    status(MusicSequenceFileCreateData(seq,kMusicSequenceFile_MIDIType,0,960,&bytes));
    if(errorCode || !bytes) return 1;
    /* Read the finished SMF back through Apple's importer before saving. */
    MusicSequence check=NULL;
    status(NewMusicSequence(&check));
    if(check) {
        status(MusicSequenceFileLoadData(check,bytes,kMusicSequenceFile_MIDIType,0));
        DisposeMusicSequence(check);
    }
    int failed=1;
    if(!errorCode) {
        FILE *file=fopen(path,"wx");
        if(!file) perror(path);
        else {
            size_t n=CFDataGetLength(bytes);
            failed=fwrite(CFDataGetBytePtr(bytes),1,n,file)!=n;
            if(fclose(file)) failed=1;
            if(failed) perror(path);
        }
    }
    CFRelease(bytes);
    return failed;
}

int exportMidi(unsigned g,unsigned v,unsigned songSeed,unsigned bars,const char *path) {
    genre=g; seed=songSeed; startScore(v);
    if(!bars) bars=music.layout?music.layout->bars:32;
    limit=bars*4;
    errorCode=0;
    MusicSequence seq=NULL;
    if(NewMusicSequence(&seq)) return 1;
    status(MusicSequenceGetTempoTrack(seq,&tracks[0]));
    bool kit=plan->kit!=KIT_NONE || plan->groove || plan->breakbeat || plan->metal || plan->frame;
    for(int i=1;i<=(kit?3:2);i++) status(MusicSequenceNewTrack(seq,&tracks[i]));
    if(plan->pad_level) status(MusicSequenceNewTrack(seq,&tracks[4]));
    if(errorCode) { DisposeMusicSequence(seq); return 1; }
    if(plan->pad_level) {
        for(int key=48;key<=72;key++) padStart[key]=-1;
        char padName[100];
        snprintf(padName,sizeof padName,"Pad - %s",padVoices[0]->name);
        label(4,0,3,padName);
        MIDIChannelMessage program={0xc3,89,0,0};
        status(MusicTrackNewMIDIChannelEvent(tracks[4],0,&program));
    }
    status(MusicTrackNewExtendedTempoEvent(tracks[0],0,music.bpm));
    label(0,0,3,music_generator_name(&music));
    if(kit) label(3,0,3,"Drums");
    for(int i=0;i<2;i++) {
        active[i]=-1;
        voices[i]=voice(i?chosen.bass->name:chosen.lead->name,i);
        char name[100];
        snprintf(name,sizeof name,"%s - %s",i?"Bass":"Lead",voices[i].name);
        label(i+1,0,3,name);
        MIDIChannelMessage program={0xc0+i,voices[i].program,0,0};
        status(MusicTrackNewMIDIChannelEvent(tracks[i+1],0,&program));
    }
    while(music.tick<=bars*8) renderBlock();
    for(int i=0;i<2;i++) change(i,limit,-1,0);
    if(plan->pad_level) updatePad(limit,false);
    label(0,limit,6,"End");
    int result=errorCode || saveSequence(seq,path);
    DisposeMusicSequence(seq);
    if(errorCode) fprintf(stderr,"MIDI export error %d\n",(int)errorCode);
    if(!result) printf("%s | %u bars at %u BPM | %s / %s\n",path,bars,music.bpm,voices[0].name,voices[1].name);
    return result;
}
