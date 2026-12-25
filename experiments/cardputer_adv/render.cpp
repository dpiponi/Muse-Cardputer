#include <stdio.h>
#include <stdlib.h>
#include "src/player.h"

/* The host uses the same stereo patch buffers and mono speaker mix. */
int main(int argc,char **argv) {
    if(argc!=5) return 2;
    int index=atoi(argv[1]), variant=atoi(argv[2]);
    if(index<0 || index>=MUSIC_GENRE_COUNT || variant<0 || variant>2) return 2;
    genre=index;
    seed=strtoul(argv[3],NULL,10);
    startScore(variant);
    fprintf(stderr,"%s seed %u, %s, %u BPM, %s / %s, %s, %s\n",
            music_generator_name(&music),seed,music_mode_name(&music),music.bpm,
            chosen.lead->name,chosen.bass->name,effects_name(&effects),music.figure_form?music.figure_form:(music.form?music.form:""));
    unsigned remaining=atoi(argv[4])*8u*tickFrames;
    while(remaining) {
        renderBlock();
        unsigned count=remaining<BUFFER?remaining:BUFFER;
        if(fwrite(audio[slot],sizeof(int16_t),count,stdout)!=count) return 1;
        remaining-=count;
    }
}
