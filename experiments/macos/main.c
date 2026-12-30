/* Terminal and Core Audio front end for the shared Muse player. */
#include <AudioToolbox/AudioToolbox.h>
#include <CoreFoundation/CoreFoundation.h>
#include <ctype.h>
#include <errno.h>
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <termios.h>
#include <unistd.h>
#include "player.h"
#include <strings.h>

int exportMidi(unsigned g,unsigned v,unsigned songSeed,unsigned bars,const char *path);

static int midiCommand(char **args) {
    char *end;
    unsigned long s=strtoul(args[1],&end,10);
    if(!*args[1] || *end || s>UINT32_MAX) return 2;
    unsigned long bars=strtoul(args[2],&end,10);
    if(!*args[2] || *end || bars>512) return 2;
    for(int i=0;i<menuCount;i++) for(int v=0;v<3;v++) {
        Music candidate;
        music_init_genre_variant(&candidate,s,menuGenres[i],v);
        if(!strcasecmp(args[0],music_generator_name(&candidate)))
            return exportMidi(menuGenres[i],v,s,bars,args[3]);
    }
    fprintf(stderr,"Unknown generator %s\n",args[0]);
    return 2;
}

static struct termios saved;
static bool keyboard;
static volatile sig_atomic_t quitting;
static OSStatus queueError;
static unsigned callbacks;
static bool silent;

static void quit(int sig) { (void)sig; quitting=1; }

static void restore(void) {
    if(keyboard) tcsetattr(STDIN_FILENO,TCSANOW,&saved);
}

static void screen(void) {
    if(isatty(STDOUT_FILENO)) fputs("\033[H\033[J",stdout);
    printf("  MUSE MUSIC BOX     /     %s\n\n"
           "  %s     %s     %u BPM\n"
           "  Lead    %s\n  Bass    %s\n  FX      %s\n\n"
           "  Volume  %u/255     Bass  %u%%     Seed  %u\n\n"
           "  P/N  Genre          G  Generator      R  Random genre and track\n"
           "  1/2  Volume       3/4  Bass           S  New seed, same generator\n"
           "    E  Toggle FX     M  Export MIDI     Q  Quit\n",
           music_genre_name(genre),music_generator_name(&music),music_mode_name(&music),
           music_bpm(&music),chosen.lead->name,chosen.bass->name,effectLabel(),
           volume,bassLevel*10,seed);
    fflush(stdout);
}

/* AudioQueue callbacks run on the main run loop, serially with key handling.
   Each queue buffer owns its samples, even across a score change. */
static void fill(AudioQueueRef queue,AudioQueueBufferRef buffer) {
    if(quitting || queueError) return;
    renderBlock();
    buffer->mAudioDataByteSize=sizeof(audio[0]);
    if(silent) memset(buffer->mAudioData,0,sizeof(audio[0]));
    else memcpy(buffer->mAudioData,audio[slot],sizeof(audio[0]));
    queueError=AudioQueueEnqueueBuffer(queue,buffer,0,NULL);
}

static void refill(void *context,AudioQueueRef queue,AudioQueueBufferRef buffer) {
    (void)context;
    ++callbacks;
    fill(queue,buffer);
}

static OSStatus setVolume(AudioQueueRef queue) {
    return AudioQueueSetParameter(queue,kAudioQueueParam_Volume,volume/255.f);
}

static int play(void) {
    AudioStreamBasicDescription format={
        .mSampleRate=RATE, .mFormatID=kAudioFormatLinearPCM,
        .mFormatFlags=kAudioFormatFlagIsSignedInteger|kAudioFormatFlagIsPacked,
        .mBytesPerPacket=2, .mFramesPerPacket=1, .mBytesPerFrame=2,
        .mChannelsPerFrame=1, .mBitsPerChannel=16
    };
    AudioQueueRef queue=NULL;
    queueError=AudioQueueNewOutput(&format,refill,NULL,CFRunLoopGetCurrent(),
                                   kCFRunLoopDefaultMode,0,&queue);
    if(!queueError) queueError=setVolume(queue);
    for(int i=0;i<3 && !queueError;i++) {
        AudioQueueBufferRef buffer;
        queueError=AudioQueueAllocateBuffer(queue,sizeof(audio[0]),&buffer);
        if(!queueError) fill(queue,buffer);
    }
    if(!queueError) queueError=AudioQueueStart(queue,NULL);
    if(!silent && !queueError) screen();
    CFAbsoluteTime deadline=CFAbsoluteTimeGetCurrent()+5;
    while(!queueError && !quitting) {
        CFRunLoopRunInMode(kCFRunLoopDefaultMode,0.01,true);
        if(silent) {
            if(callbacks>=6 || CFAbsoluteTimeGetCurrent()>deadline) break;
            continue;
        }
        struct pollfd input={STDIN_FILENO,POLLIN,0};
        int ready=poll(&input,1,0);
        if(ready<0 && errno==EINTR) continue;
        if(ready<0) { perror("poll"); break; }
        if(!ready) continue;
        unsigned char ch;
        if(read(STDIN_FILENO,&ch,1)!=1) break;
        char key=tolower(ch);
        if(key=='q') break;
        if(key=='m') {
            char path[120];
            snprintf(path,sizeof path,"%s-%u.mid",music_generator_name(&music),seed);
            exportMidi(genre,music.generator,seed,0,path);
            fflush(stdout);
            continue;
        }
        if(!key || !strchr(playerKeys,key)) continue;
        playerKey(key,arc4random());
        if(key=='1' || key=='2') queueError=setVolume(queue);
        screen();
    }
    quitting=1;
    if(queue) AudioQueueDispose(queue,true);
    if(queueError) {
        fprintf(stderr,"AudioQueue error %d. Check the Mac audio output.\n",(int)queueError);
        return 1;
    }
    if(silent) {
        printf("Silent playback returned %u buffers\n",callbacks);
        return callbacks<6;
    }
    return 0;
}

static int check(void) {
    unsigned count=0;
    for(int i=0;i<menuCount;i++) {
        genre=menuGenres[i];
        seed=71;
        startScore(0);
        for(int v=0;v<3;v++) {
            if(music.generator!=v || seed!=71) return 1;
            int peak=0;
            for(int b=0;b<100;b++) {
                renderBlock();
                for(int j=0;j<BUFFER;j++) {
                    int sample=abs(audio[slot][j]);
                    if(sample>peak) peak=sample;
                }
            }
            if(!peak) { fprintf(stderr,"Silent: %s\n",music_generator_name(&music)); return 1; }
            ++count;
            playerKey('e',0); renderBlock(); playerKey('e',0);
            playerKey('g',0);
        }
        playerKey('s',72);
        if(seed!=72 || music.generator!=0) return 1;
        playerKey('n',73);
        if(genre!=menuGenres[(i+1)%menuCount]) return 1;
        playerKey('p',74);
        if(genre!=menuGenres[i]) return 1;
    }
    playerKey('r',7);
    if(genre!=menuGenres[2] || music.generator!=1 || seed!=7) return 1;
    playerKey('1',0); playerKey('3',0);
    if(seed!=7 || volume!=120 || bassLevel!=9) return 1;
    playerKey('2',0); playerKey('4',0);
    if(volume!=128 || bassLevel!=10) return 1;
    printf("Checked %u generators and playback controls\n",count);
    return 0;
}

int main(int argc,char **argv) {
    if(argc==6 && !strcmp(argv[1],"--midi")) return midiCommand(argv+2);
    if(argc==2 && !strcmp(argv[1],"--check")) return check();
    silent=argc==2 && !strcmp(argv[1],"--check-audio");
    if(argc!=1 && !silent) {
        fprintf(stderr,"Usage: %s [--check | --check-audio | --midi GENERATOR SEED BARS FILE]\n",argv[0]);
        return 2;
    }
    signal(SIGINT,quit);
    signal(SIGTERM,quit);
    signal(SIGHUP,quit);
    signal(SIGPIPE,quit);
    if(!silent && isatty(STDIN_FILENO)) {
        if(tcgetattr(STDIN_FILENO,&saved)) { perror("tcgetattr"); return 1; }
        struct termios raw=saved;
        raw.c_lflag&=~(ICANON|ECHO);
        raw.c_cc[VMIN]=1;
        raw.c_cc[VTIME]=0;
        raw.c_cc[VSUSP]=_POSIX_VDISABLE;
        atexit(restore);
        keyboard=true;
        if(tcsetattr(STDIN_FILENO,TCSANOW,&raw)) { perror("tcsetattr"); return 1; }
    }
    seed=arc4random();
    startScore(-1);
    return play();
}
