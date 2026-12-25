#include "music.h"
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <errno.h>

#define RATE 48000
#define BLOCK 256
void lead_patch_init(void);
void lead_patch_render(float,float,const float*,float*,int);
void bass_patch_init(void);
void bass_patch_render(float,float,const float*,float*,int);
static void u16(FILE *f,uint16_t n) { fputc(n&255,f);fputc(n>>8,f); }
static void u32(FILE *f,uint32_t n) { u16(f,(uint16_t)n);u16(f,(uint16_t)(n>>16)); }
static int number(const char *s,unsigned long *v) { char *end; errno=0; *v=strtoul(s,&end,10); return !errno && *s && *end==0 && *s!='-'; }
int main(int argc,char **argv) {
    if (argc<2 || argc>6) { fprintf(stderr,"Usage: %s output.wav [bars 1..1024] [seed] [genre 0..%d] [generator 0..2]\n",argv[0],MUSIC_GENRE_COUNT-1); return 2; }
    unsigned long bars=16,seed=47,genre=MUSIC_GOTH,generator=0;
    if ((argc>2 && !number(argv[2],&bars)) || (argc>3 && !number(argv[3],&seed)) || (argc>4 && !number(argv[4],&genre)) || (argc>5 && !number(argv[5],&generator)) || bars<1 || bars>1024 || seed>UINT32_MAX || genre>=MUSIC_GENRE_COUNT || generator>=3) { fputs("Invalid bars or seed\n",stderr); return 2; }
    FILE *f=fopen(argv[1],"wb"); if(!f) {perror(argv[1]);return 1;}
    Music m;
    if(argc>5) music_init_genre_variant(&m,(uint32_t)seed,(uint8_t)genre,(uint8_t)generator);
    else music_init_genre(&m,(uint32_t)seed,(uint8_t)genre);
    printf("%s / %s\n",music_genre_name(m.genre),music_generator_name(&m));
    unsigned tick_frames=RATE*30u/music_bpm(&m);
    uint32_t count=(uint32_t)bars*8u*tick_frames, bytes=count*2;
    fwrite("RIFF",1,4,f);u32(f,36+bytes);fwrite("WAVEfmt ",1,8,f);u32(f,16);u16(f,1);u16(f,1);u32(f,RATE);u32(f,RATE*2);u16(f,2);u16(f,16);fwrite("data",1,4,f);u32(f,bytes);
    lead_patch_init();bass_patch_init();
    float lead[BLOCK*2],bass[BLOCK*2],control[1]={0};
    for (unsigned long t=0;t<bars*8;t++) {
        MusicEvent e=music_next(&m);
        if(t%8==0) printf("bar %lu chord %u section %u\n",t/8+1,e.chord,e.section);
        for (unsigned offset=0;offset<tick_frames;) {
            unsigned n=tick_frames-offset; if(n>BLOCK)n=BLOCK;
            int gate=offset<tick_frames*4/5;
            if(gate && offset+n>tick_frames*4/5)n=tick_frames*4/5-offset;
            int bass_note=e.bass, bass_gate=gate;
            if(m.pulse) {
                unsigned end=music_pulse(&m,t,offset,tick_frames,&bass_note,&bass_gate);
                if(n>end-offset)n=end-offset;
            }
            lead_patch_render((e.melody-60)/120.0f,(gate || e.lead_link) && (e.melody_on || e.lead_tie),control,lead,n);
            bass_patch_render((bass_note-60)/120.0f,(bass_gate || e.bass_link) && (e.bass_on || e.bass_tie),control,bass,n);
            for(unsigned i=0;i<n;i++) {
                float sample=lead[2*i]*0.25f+bass[2*i]*0.35f;
                unsigned long frame=t*tick_frames+offset+i;
                if(frame<24000) sample*=frame/24000.0f;
                if(count-frame<24000) sample*=(count-frame)/24000.0f;
                if(sample>1)sample=1; if(sample< -1)sample=-1;
                int16_t pcm=(int16_t)(sample*30000);u16(f,(uint16_t)pcm);
            }
            offset+=n;
        }
    }
    if(fclose(f)) {perror("write");return 1;}
    printf("Wrote %s: %lu bars, seed %lu, %u BPM; Music state %zu bytes\n",argv[1],bars,seed,music_bpm(&m),sizeof(Music));
    return 0;
}
