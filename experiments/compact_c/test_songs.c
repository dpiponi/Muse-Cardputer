#include "music.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>

enum { SEEDS=256 };
static unsigned distinct(unsigned *values) {
    unsigned count=0;
    for(int i=0;i<SEEDS;i++) {
        int j=0;
        while(j<i && values[j]!=values[i]) ++j;
        count+=j==i;
    }
    return count;
}
static void check_repertoire(void) {
    unsigned songs=0;
    for(unsigned g=0;g<MUSIC_GENRE_COUNT;g++) for(unsigned v=0;v<3;v++) {
        Music m;
        music_init_genre_variant(&m,0,g,v);
        if(!m.form || m.pulse) continue;
        ++songs;
        unsigned hooks[SEEDS]={0}, rhythms[SEEDS], keys=0;
        signed char openings[SEEDS][16]={{0}};
        unsigned unique=0;
        for(unsigned seed=0;seed<SEEDS;seed++) {
            music_init_genre_variant(&m,seed,g,v);
            assert(!m.pulse);
            rhythms[seed]=m.lead_mask;
            for(unsigned i=0;i<8;i++) hooks[seed]=8*hooks[seed]+m.theme[i];
            unsigned first=0;
            for(unsigned t=0;t<16;t++) {
                MusicEvent e=music_next(&m);
                if(!t) keys|=1u<<(e.bass%12);
                if(!e.melody_on) continue;
                if(!first) first=e.melody;
                openings[seed][t]=(int)e.melody-(int)first+32;
            }
            unsigned j=0;
            while(j<seed && memcmp(openings[j],openings[seed],16)) ++j;
            unique+=j==seed;
        }
        printf("%s: %u hooks, %u openings ignoring key, %u keys, %u rhythms\n",
               music_generator_name(&m),distinct(hooks),unique,__builtin_popcount(keys),distinct(rhythms));
        assert(unique>100 && distinct(hooks)>100 && distinct(rhythms)>=3 && __builtin_popcount(keys)>=4);
    }
    assert(songs>=10); /* Drop Hammer now uses Figures. */
}

/* Shadow Melody repeats the pickup and sustains the leap over three eighths. */
static void check_vocal_hook(void) {
    for(unsigned seed=0;seed<SEEDS;seed++) {
        Music m;
        music_init_genre_variant(&m,seed,MUSIC_GOTH,1);
        int previous=0, pickup=0, peak=0;
        for(unsigned t=0;t<128;t++) {
            MusicEvent e=music_next(&m);
            if(e.lead_tie) assert(!e.melody_on && e.melody==previous);
            if((t/8)%2==0) {
                switch(t%8) {
                    case 1:
                        assert(e.melody_on);
                        if(t%32==1) pickup=e.melody;
                        else assert(e.melody==pickup);
                        break;
                    case 2: assert(e.melody_on && e.melody==pickup); break;
                    case 5:
                        assert(e.melody_on && e.lead_link && abs(e.melody-pickup)>=5);
                        if(t%32==5) peak=e.melody;
                        else assert(e.melody==peak);
                        break;
                    case 6: assert(e.lead_tie && e.lead_link); break;
                    case 7: assert(e.lead_tie && !e.lead_link); break;
                }
            }
            previous=e.melody;
        }
    }
}

static void check_figures(void) {
    unsigned total=0;
    for(unsigned g=0;g<MUSIC_GENRE_COUNT;g++) for(unsigned v=0;v<3;v++) {
        Music m;
        music_init_genre_variant(&m,0,g,v);
        if(!m.figure_form) continue;
        ++total;
        unsigned pairs[SEEDS], rhythms[SEEDS], bass[SEEDS], unique=0;
        signed char openings[SEEDS][32]={{0}};
        for(unsigned seed=0;seed<SEEDS;seed++) {
            Music again;
            music_init_genre_variant(&m,seed,g,v);
            music_init_genre_variant(&again,seed,g,v);
            assert(m.line[0]!=m.line[1]);
            assert(m.figure_form[0]=='A' && strchr(m.figure_form,'B'));
            pairs[seed]=m.line[0]*8+m.line[1];
            rhythms[seed]=m.lead_mask;
            bass[seed]=m.bass_mask;
            int first=-1;
            for(unsigned t=0;t<32;t++) {
                MusicEvent e=music_next(&m), repeat=music_next(&again);
                assert(e.melody==repeat.melody && e.bass==repeat.bass);
                if(!e.melody_on) continue;
                if(first<0) first=e.melody;
                openings[seed][t]=(int)e.melody-first+48;
            }
            assert(first>=0);
            unsigned j=0;
            while(j<seed && memcmp(openings[j],openings[seed],32)) ++j;
            unique+=j==seed;
        }
        printf("%s: %u four-bar openings ignoring key, %u figure pairs, %u rhythms, %u bass patterns\n",
               music_generator_name(&m),unique,distinct(pairs),distinct(rhythms),distinct(bass));
        assert(unique>80 && distinct(pairs)>=24 && distinct(rhythms)>=3 && distinct(bass)>=3);
    }
    assert(total>=10);
}

static void check_sections(void) {
    unsigned seen=0;
    for(unsigned seed=0;seed<48;seed++) {
        Music m;
        music_init_genre_variant(&m,seed,MUSIC_DARKSYNTH,0);
        unsigned bars=m.layout->bars;
        assert(bars==36 || bars==44);
        const SongSection *intro=m.part;
        for(unsigned bar=0;bar<=bars;bar++) {
            unsigned hits=0;
            for(unsigned k=0;k<8;k++) {
                MusicEvent e=music_next(&m);
                hits+=e.melody_on;
                if(bar<4 || bar==bars) {
                    assert(m.part==intro && m.part_bar==bar%bars);
                    assert(m.part->drums==DRUMS_KICK && m.part->length==3);
                }
                if(m.part->drums==DRUMS_OFF) seen|=1;
                if(m.part->bass==BASS_ROOTS || m.part->bass==BASS_DOUBLE) {
                    int note=e.bass, gate;
                    music_pulse(&m,e.tick,500,1001,&note,&gate);
                    if(m.part->bass==BASS_ROOTS) assert(!gate);
                    else {
                        assert(gate && note==e.bass+12 && m.part->distortion>1);
                        seen|=2;
                    }
                }
            }
            if(bar<4) assert(hits==2 && m.part_pos==2*(bar+1)%3);
            if(m.part->build) {
                assert(hits==m.part_bar+1);
                seen|=4;
            }
        }
    }
    assert(seen==7);
}

static void check_arrangements(void) {
    const unsigned scores[][2]={{MUSIC_SYNTHWAVE,1},{MUSIC_GOTH,0},{MUSIC_BERLIN_SCHOOL,1},{MUSIC_TRANCE,1},{MUSIC_IDM,1},{MUSIC_SEVENTIES,1}};
    for(unsigned i=0;i<sizeof(scores)/sizeof(scores[0]);i++) {
        unsigned lengths[SEEDS]={0};
        for(unsigned seed=0;seed<SEEDS;seed++) {
            Music m;
            music_init_genre_variant(&m,seed,scores[i][0],scores[i][1]);
            assert(m.layout && m.layout->count_attacks);
            lengths[seed]=m.layout->bars;
            const SongSection *first=m.part;
            unsigned solo=0;
            for(unsigned t=0;t<=8*m.layout->bars;t++) {
                MusicEvent e=music_next(&m);
                if(m.genre==MUSIC_SEVENTIES) assert(m.part->distortion==1);
                if(m.genre==MUSIC_GOTH && !m.part->keep) {
                    assert(!e.melody_on);
                    solo++;
                }
                if(m.part->bass==BASS_OFF) assert(!e.bass_on);
            }
            assert(m.part==first && !m.part_bar);
            if(m.genre==MUSIC_GOTH) assert(solo==16);
        }
        assert(distinct(lengths)>=3);
    }
}

int main(void) {
    check_arrangements();
    check_sections();
    check_figures();
    check_vocal_hook();
    check_repertoire();
    signed char openings[SEEDS][16]={{0}};
    unsigned unique=0;
    unsigned themes[SEEDS]={0}, keys=0, pairs=0, lengths=0;
    unsigned rhythms[SEEDS], pulses[SEEDS]={0}, forms[SEEDS]={0};
    for(unsigned seed=0;seed<SEEDS;seed++) {
        Music m;
        music_init_genre_variant(&m,seed,MUSIC_SEVENTIES,1);
        assert(m.form && m.pulse && m.voice_pair<3);
        assert(m.theme[0]==0 || m.theme[0]==2 || m.theme[0]==4);
        assert(m.theme[7]==0 || m.theme[7]==4 || m.theme[7]==7);
        for(int i=0;i<8;i++) {
            if(i) {
                int d=abs(m.theme[i]-m.theme[i-1]);
                assert(i==2 ? d==3 || d==4 : d==1 || d==2);
            }
            themes[seed]=8*themes[seed]+m.theme[i];
        }
        for(const char *p=m.form;*p;p++) forms[seed]=5*forms[seed]+*p;
        for(const char *p=m.pulse;*p;p++) pulses[seed]=3*pulses[seed]+(*p=='r'?1:*p=='o'?2:0);
        rhythms[seed]=m.lead_mask;
        lengths|=1u<<m.chord_bars;
        pairs|=1u<<m.voice_pair;
        uint8_t original[8]; memcpy(original,m.theme,8);
        unsigned previous=0, first=0;
        for(unsigned t=0;t<1024;t++) {
            MusicEvent e=music_next(&m);
            if(!t) keys|=1u<<(e.bass%12);
            if(t%(8*m.chord_bars)) assert(e.chord==previous);
            if(t%64==0) assert(e.chord==0);
            previous=e.chord;
            if(t<16 && e.melody_on) {
                if(!first) first=e.melody;
                openings[seed][t]=(int)e.melody-(int)first+32;
            }
            if(t<8) for(int half=0;half<2;half++) {
                int note=e.bass, gate;
                unsigned start=half*500;
                unsigned end=music_pulse(&m,t,start,1001,&note,&gate);
                char symbol=m.pulse[2*t+half];
                assert(gate==(symbol!='.') && note==e.bass+12*(symbol=='o'));
                assert(end>start && end<=(half?1001:500));
            }
        }
        unsigned j=0;
        while(j<seed && memcmp(openings[j],openings[seed],16)) ++j;
        unique+=j==seed;
        assert(!memcmp(original,m.theme,8));
    }
    printf("Motor City, %d seeds: %u hooks, %u two-bar openings ignoring key, %u keys, %u rhythms, %u pulses, %u forms\n",
           SEEDS,distinct(themes),unique,__builtin_popcount(keys),
           distinct(rhythms),distinct(pulses),distinct(forms));
    assert(distinct(themes)>180 && unique>160);
    assert(__builtin_popcount(keys)==6 && pairs==7 && lengths==6);
    assert(distinct(rhythms)==5 && distinct(pulses)==5 && distinct(forms)==4);
}
