#include "music.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>

static void check(unsigned genre,unsigned variant,uint32_t seed,int canon) {
    Music m;
    music_init_genre_variant(&m,seed,genre,variant);
    MusicEvent history[8]={0}, prev={0};
    int upper=0,lower=0,parallel=0,contrary=0,same=0;
    int solo=0,shared=0,run=0,longest=0,lead=0,bass=0;
    for(unsigned t=0;t<192*8;t++) {
        MusicEvent e=music_next(&m);
        assert(e.lead_tie==prev.lead_link && e.bass_tie==prev.bass_link);
        if(e.lead_tie) assert(!e.melody_on && e.melody==prev.melody);
        if(e.bass_tie) assert(!e.bass_on && e.bass==prev.bass);
        if(canon) {
            MusicEvent delayed=history[t%8];
            assert(e.bass_on==delayed.melody_on);
            assert(e.bass_tie==delayed.lead_tie && e.bass_link==delayed.lead_link);
            if(e.bass_on || e.bass_tie) assert(e.bass+12==delayed.melody);
            history[t%8]=e;
        }
        prev=e;
        lead+=e.melody_on;
        bass+=e.bass_on;
        if(t%8==7) {
            if(t/8%2) assert(bass>lead);
            else assert(lead>bass);
            lead=bass=0;
        }
        if(t<8) continue;
        if(e.melody_on!=e.bass_on) { solo++; run=0; }
        else if(++run>longest) longest=run;
        if(!e.melody_on || !e.bass_on) continue;
        ++shared;
        if(upper) {
            int direction=(e.melody-upper)*(e.bass-lower);
            contrary+=direction<0;
            same+=direction>0;
            int gap=abs(upper-lower)%12;
            if(direction>0 && (gap==0 || gap==7) && gap==abs(e.melody-e.bass)%12)
                ++parallel;
        }
        upper=e.melody;
        lower=e.bass;
    }
    if(seed==1110369863u)
        printf("%s: %d shared attacks, %d independent, longest sync %d ticks, %d contrary, %d similar, %d parallel perfect intervals\n",
               music_generator_name(&m),shared,solo,longest,contrary,same,parallel);
    assert(longest<16 && solo>300);
    if(canon) assert(contrary>same && parallel*20<shared);
}
static void check_solved_parts(void) {
    unsigned contrary=0, similar=0, pairs=0, answers=0;
    for(unsigned variant=1;variant<=2;variant++) for(unsigned seed=0;seed<96;seed++) {
        Music m;
        music_init_genre_variant(&m,seed,MUSIC_BAROQUE,variant);
        MusicEvent last={0};
        int upper=0, lower=0;
        for(unsigned t=0;t<512;t++) {
            MusicEvent e=music_next(&m);
            assert(e.bass_on!=e.bass_tie);
            if(e.bass_tie) assert(last.bass_link && last.bass==e.bass);
            if(e.melody_on) assert(e.melody>=e.bass+3);
            if(variant==1) {
                if(!e.melody_on) { assert(e.bass_on); answers++; }
                if(e.melody_on && e.bass_on) {
                    int motion=(e.melody-upper)*(e.bass-lower);
                    if(upper) { contrary+=motion<0; similar+=motion>0; }
                    upper=e.melody;
                    lower=e.bass;
                }
            } else {
                assert(e.melody_on && e.bass_on==(t%2==0));
                if(t%2) {
                    unsigned tones=(1u<<(e.melody%12)) | (1u<<(last.melody%12))
                                   | (1u<<(e.bass%12));
                    assert(__builtin_popcount(tones)==3);
                    ++pairs;
                }
            }
            last=e;
        }
    }
    printf("Invention: %u contrary, %u similar, %u solo answers. Weave: %u complete triads.\n",
           contrary, similar, answers, pairs);
    assert(contrary>similar && answers>5000);
}

int main(void) {
    check_solved_parts();
    for(unsigned i=0;i<25;i++) {
        uint32_t seed=i?i:1110369863u;
        check(MUSIC_BAROQUE,0,seed,1);
        check(MUSIC_BERLIN_SCHOOL,2,seed,0);
        check(MUSIC_CHIPTUNE,2,seed,0);
    }
    return 0;
}
