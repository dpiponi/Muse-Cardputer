#include "music.h"
#include <stdlib.h>
#include <string.h>

typedef struct { const char *name; uint8_t bpm; } Profile;
typedef struct {
    uint8_t first, routes[7][8];
    uint8_t key_count; const uint8_t *keys;
    uint8_t length_count; const uint8_t *lengths;
    uint8_t rhythm_count; const uint8_t *rhythms;
    uint8_t pulse_count; const char *const *pulses;
    const SongSection *parts;
    uint8_t form_count; const SongForm *forms;
    uint16_t lead_pitch_classes;
} SongPlan;
typedef struct {
    uint8_t count, bars_per_part;
    const int8_t (*bars)[8];
    const uint8_t *order;
    uint8_t key_count; const uint8_t *keys;
    uint8_t lead_count; const uint8_t *leads;
    uint8_t bass_count; const uint8_t *basses;
    uint8_t form_count; const char *const *forms;
} Figures;
typedef struct {
    float contrary, similar, parallel_perfect, too_close;
    uint8_t separation;
    float intervals[2][12];
} VoiceWeights;
typedef struct {
    uint8_t centre, separation, variation, leap_after, leap, repeat, similar, parallel_perfect;
    uint8_t intervals[12];
} BassCosts;
typedef struct { uint8_t attacks, ties; } Rhythm;
typedef struct { Rhythm busy, sparse; } RhythmPair;
typedef struct { uint8_t count; const RhythmPair *pairs; } Duet;
typedef struct {
    uint8_t bells, rows, gap, change_count, notes[6], changes[12];
    const uint32_t *fallback;
} PermutationPlan;
typedef struct {
    uint8_t low, high, modes[3], bars, variation, octave_lift;
    const Rhythm *entries;
    const int8_t *contour;
    const uint8_t (*runs)[8];
    const SongPlan *song;
    const Figures *figures;
    const Duet *duet;
    const VoiceWeights *weights;
    const BassCosts *costs;
    const PermutationPlan *permutations;
} Phrase;
/* Three independently designed arrangements per genre. Their algorithms
   and harmony models are shared building blocks; masks, phrasing and bass
   movement are chosen for each named arrangement. */
enum { FLOW, MOTIF, ARPEGGIO };
enum { OCTAVE_CANON=3, CONTRARY_ANSWER, COMPLETE_TRIADS };
typedef struct { const char *name; uint8_t kind, lead_mask, bass_mask, chord_bars, shape, bass_style, center, lead_variation, bass_variation, goals[8], notes[8], leap;
    int8_t repeats, steps, all_bars, chord_repeats, fifths;
} Arrangement;
#include "arrangements.h"
static const uint8_t scales[8][18]={
 {53,56,57,59,60,62,64,65,67,68,69,71,72,74,76,77,79,81},
 {53,55,57,59,60,62,64,65,67,69,71,72,74,76,77,79,81,83},
 {55,57,59,60,62,64,65,67,69,71,72,74,76,77,79,81,83,84},
 /* A Phrygian and A harmonic minor, respectively. */
 {53,55,57,58,60,62,64,65,67,69,70,72,74,76,77,79,81,82},
 {53,56,57,59,60,62,64,65,68,69,71,72,74,76,77,80,81,83},
 /* A Dorian, A Mixolydian, F Lydian. */
 {54,55,57,59,60,62,64,66,67,69,71,72,74,76,78,79,81,83},
 {54,55,57,59,61,62,64,66,67,69,71,73,74,76,78,79,81,83},
 {53,55,57,59,60,62,64,65,67,69,71,72,74,76,77,79,81,83}
};
static const uint16_t masks[8][5]={
 {0x211,0x221,0x224,0x910,0x091},
 {0x211,0x884,0x224,0x890,0x091},
 {0x091,0x211,0x221,0x884,0x890},
 {0x211,0x424,0x224,0x484,0x091},
 {0x211,0x221,0x224,0x910,0x111},
 {0x211,0x884,0x244,0x890,0x091},
 {0x212,0x884,0x244,0x890,0x844},
 {0x221,0x884,0x091,0x890,0x224}
};
static const uint8_t roots[8][5]={
 {45,41,38,40,48},{45,43,38,40,48},{48,45,41,43,40},
 {45,46,38,43,48},{45,41,38,40,48},{45,43,38,40,48},
 {45,43,38,40,47},{41,43,48,40,38}
};
static const char *const mode_names[]={
 "A minor + G#","A natural minor","C major","A Phrygian",
 "A harmonic minor","A Dorian","A Mixolydian","F Lydian"
};
static const int8_t steps[]={-3,-2,-1,0,1,2,3};
static uint32_t tempo_random(uint32_t x) {
 x^=x>>16; x*=0x7feb352du; x^=x>>15; x*=0x846ca68bu; return x^(x>>16);
}

static uint8_t valid_genre(uint8_t genre) {
    if(genre<MUSIC_GENRE_COUNT) return genre;
    return MUSIC_GOTH<MUSIC_GENRE_COUNT ? MUSIC_GOTH : 0;
}
const char *music_genre_name(uint8_t genre) { return profiles[valid_genre(genre)].name; }
unsigned music_genre_bpm(uint8_t genre) { return profiles[valid_genre(genre)].bpm; }
/* Choose a close inversion with the least movement from the previous chord.
   For seventh chords the bass supplies the foundation and we omit the fifth. */
void music_voicing(const Music *m,int seventh,uint8_t notes[3]) {
    unsigned mask=masks[m->family][m->chord];
    if(seventh) {
        int root=roots[m->family][m->chord]%12;
        unsigned scale=0;
        for(int i=0;i<18;i++) scale|=1u<<(scales[m->family][i]%12);
        int below=(root+11)%12;
        if(!(scale & (1u<<below))) below=(root+10)%12;
        /* Keep root and third, including on augmented triads. */
        unsigned lower=(1u<<root)|(1u<<((root+3)%12))|(1u<<((root+4)%12));
        mask=(mask & lower) | (1u<<below);
    }
    uint8_t window[3]={0}, best[3]={0};
    int cost=100000, count=0;
    for(int k=48;k<=72;k++) {
        if(!(mask & (1u<<((k-m->transpose)%12)))) continue;
        window[0]=window[1]; window[1]=window[2]; window[2]=k;
        if(++count<3) continue;
        int distance=abs(window[1]-60);
        for(int j=0;j<3;j++) {
            int delta=window[j]-(notes[j]?notes[j]:56+4*j);
            distance+=delta*delta;
        }
        if(distance<cost) { cost=distance; memcpy(best,window,3); }
    }
    memcpy(notes,best,3);
}

unsigned music_chord_root(const Music *m) { return roots[m->family][m->chord]+m->transpose; }
unsigned music_bpm(const Music *m) { return m->bpm; }
int music_uses_permutation_rows(const Music *m) {
    return phrases[m->genre][m->generator].permutations != NULL;
}
const char *music_mode_name(const Music *m) {
    if(music_uses_permutation_rows(m)) return "Permutation rows";
    return m->mode_label[0]?m->mode_label:mode_names[m->family];
}
int music_is_octave_canon(const Music *m) { return arrangements[m->genre][m->generator].bass_style==OCTAVE_CANON; }
const char *music_generator_name(const Music *m) { return arrangements[m->genre][m->generator].name; }
/* Each choice has a separate stream so changing a palette keeps the hook. */
static void set_key(Music *m,unsigned key) {
    static const char *const names[]={"C","C#","D","Eb","E","F","F#","G","Ab","A","Bb","B"};
    int shift=(int)key-roots[m->family][0]%12;
    m->transpose=shift>5?shift-12:shift< -6?shift+12:shift;
    strcpy(m->mode_label,names[key]);
    strcat(m->mode_label,strchr(mode_names[m->family],' '));
}

static void start_figures(Music *m,const Figures *f,uint32_t seed) {
    set_key(m,f->keys[tempo_random(seed^0x14271u)%f->key_count]);
    m->lead_mask=f->leads[tempo_random(seed^0xf84au)%f->lead_count];
    m->bass_mask=f->basses[tempo_random(seed^0xc63d5a91u)%f->bass_count];
    m->figure_form=f->forms[tempo_random(seed^0xb851u)%f->form_count];
    m->line[0]=tempo_random(seed^0x2e87u)%f->count;
    m->line[1]=(m->line[0]+1+tempo_random(seed^0x3bd4u)%(f->count-1))%f->count;
}

static void start_song(Music *m,const SongPlan *song,uint32_t seed) {
    set_key(m,song->keys[tempo_random(seed^0x14271u)%song->key_count]);
    m->chord_bars=song->lengths[tempo_random(seed^0x273au)%song->length_count];
    m->lead_mask=song->rhythms[tempo_random(seed^0xf84au)%song->rhythm_count];
    if(song->pulse_count) m->pulse=song->pulses[tempo_random(seed^0xd9c2u)%song->pulse_count];
    m->layout=&song->forms[tempo_random(seed^0xb851u)%song->form_count];
    m->form=m->layout->label;
    m->part=song->parts+m->layout->order[0];
    unsigned allowed=song->first;
    for(unsigned i=0;i<8;i++) {
        unsigned rank=tempo_random(seed+0x9e3779b9u*(i+1))%__builtin_popcount(allowed);
        while(rank) { allowed&=allowed-1; --rank; }
        m->theme[i]=__builtin_ctz(allowed);
        if(i<7) allowed=song->routes[i][m->theme[i]];
    }
}

/* Resolve the compact sequence once per bar, including at wraparound. */
static void enter_bar(Music *m,const SongPlan *song,unsigned bar) {
    unsigned local=bar%m->layout->bars;
    const uint8_t *order=m->layout->order;
    while(local>=song->parts[*order].bars) {
        local-=song->parts[*order].bars;
        ++order;
    }
    m->part=song->parts+*order;
    m->part_bar=local;
    if(!local) m->part_pos=0;
}

/* Count attacks rather than rests. A sparse rhythm stretches the hook. */
static int theme_target(const Music *m,const Arrangement *a,unsigned bar,unsigned beat,const SongSection *part,unsigned attacks) {
    /* Letter forms historically count the seed rhythm before thinning. */
    unsigned mask=m->layout->count_attacks ? attacks : m->lead_mask;
    unsigned pos=(m->part_pos+__builtin_popcount(mask&((1u<<beat)-1)))%part->length;
    pos=part->order[pos];
    int tonic=0;
    for(int i=0;i<=10;i++)
        if(scales[m->family][i]%12==roots[m->family][0]%12 &&
           (tonic==0 || abs(i-a->center)<abs(tonic-a->center))) tonic=i;
    int offset=part->direction*m->theme[pos]+part->offset;
    if(part->descend) offset-=m->part_bar%part->descend;
    /* Alternate a statement with a short, seed-dependent answer. */
    if(bar%4>=2) offset+=m->motif[(bar/2)%8]/2;
    return tonic+offset;
}

static uint32_t swap_places(uint32_t row,unsigned changes) {
    for(unsigned at=0;changes;at+=3,changes>>=1) {
        if(!(changes&1)) continue;
        uint32_t difference=((row>>at)^(row>>(at+3)))&7u;
        row^=(difference<<at)|(difference<<(at+3));
    }
    return row;
}

/* Count candidate changes, including rejected ones, against one shared budget. */
static int find_permutation_block(const PermutationPlan *plan,uint32_t *path,
                                  unsigned depth,uint32_t seed,unsigned *budget) {
    unsigned first=tempo_random(seed^path[depth-1]^depth)%plan->change_count;
    for(unsigned i=0;i<plan->change_count && *budget;i++) {
        --*budget;
        unsigned move=plan->changes[(first+i)%plan->change_count];
        uint32_t next=swap_places(path[depth-1],move);
        if(depth==plan->rows) {
            if(next==path[0]) return 1;
            continue;
        }
        unsigned earlier=0;
        while(earlier<depth && path[earlier]!=next) ++earlier;
        if(earlier<depth) continue;
        path[depth]=next;
        if(find_permutation_block(plan,path,depth+1,seed,budget)) return 1;
    }
    return 0;
}

void music_init_genre_variant(Music *m,uint32_t seed,uint8_t genre,uint8_t generator) {
    m->genre=valid_genre(genre);
    m->generator=generator<3?generator:0;
    const Arrangement *a=&arrangements[m->genre][m->generator];
    memset(m->canon,0,sizeof(m->canon));
    memset(m->lower,0,sizeof(m->lower));
    m->shared_upper=m->shared_lower=0;
    m->rhythm_rng=seed^0x5938c347u;
    m->lead_ties=m->bass_ties=m->prior_lower=m->rhythm_pair=0;
    m->last_attack=-1; m->melody_rng=seed^0x59381ae7u;
    m->harmony_rng=seed^0x1234u;
    motion_init(&m->motion,seed^0x4567u);sections_init(&m->section_stream,seed^0x789au);
    m->lead_mask=(tempo_random(seed^0xe9b4712du)&1u)?a->lead_variation:a->lead_mask;
    m->bass_mask=(tempo_random(seed^0xc63d5a91u)&1u)?a->bass_variation:a->bass_mask;
    m->tick=0;m->pitch_index=(int8_t)a->center;m->section=0;m->chord=0;
    for(unsigned i=0;i<8;i++) m->motif[i]=(int8_t)steps[motion_next(&m->motion)];
    const Phrase *phrase=&phrases[m->genre][m->generator];
    if(phrase->permutations) {
        const PermutationPlan *plan=phrase->permutations;
        unsigned budget=768;
        m->permutation_path[0]=plan->fallback[0];
        if(!find_permutation_block(plan,m->permutation_path,1,seed,&budget))
            memcpy(m->permutation_path,plan->fallback,plan->rows*sizeof(uint32_t));
    }
    m->family=phrase->modes[(seed^(seed>>16))%3];
    m->layout=NULL; m->part=NULL; m->part_bar=m->part_pos=0;
    m->form=m->pulse=m->figure_form=NULL;
    m->mode_label[0]=0;
    if(phrase->figures) start_figures(m,phrase->figures,seed);
    if(!phrase->figures) m->transpose=0;
    m->chord_bars=a->chord_bars;
    m->voice_pair=tempo_random(seed^0xd79a5u)%3;
    if(phrase->song) start_song(m,phrase->song,seed);
    unsigned lo=phrase->low, hi=phrase->high;
    m->bpm=(uint8_t)(lo+tempo_random(seed^0x54b3a297u)%(hi-lo+1u));
}
void music_init_genre(Music *m,uint32_t seed,uint8_t genre) {
    music_init_genre_variant(m,seed,genre,(uint8_t)(tempo_random(seed^0xa6173c5du)%3u));
}
void music_init(Music *m,uint32_t seed) { music_init_genre(m,seed,MUSIC_TRANCE); }

static float bias(int preference) {
    return preference>0 ? 3.f : preference==0 ? 1.f : preference==-1 ? 1.f/3.f : 0.f;
}

/* Normalize before conditioning so future goals use the same preferences. */
static void chord_bias(float out[5][5],const Arrangement *a,const uint8_t *root) {
    for(int i=0;i<5;i++) {
        float sum=0;
        for(int j=0;j<5;j++) {
            float w=chord_weights[a->kind][i][j];
            if(i==j) w*=bias(a->chord_repeats);
            if((root[j]+12-root[i])%12==5) w*=bias(a->fifths);
            out[i][j]=w;
            sum+=w;
        }
        for(int j=0;j<5;j++) out[i][j]/=sum;
    }
}

/* Weight each legal move by the probability of reaching the next
   required chord from there. Once there, later goals are independent
   of the route we took (one state per chord). */
static uint8_t next_chord(Music *m,const Arrangement *a,unsigned change) {
    const float (*p)[5]=chord_weights[a->kind];
    float adjusted[5][5];
    if(a->chord_repeats || a->fifths) {
        chord_bias(adjusted,a,roots[m->family]);
        p=adjusted;
    }
    unsigned length=m->chord_bars==2?4:8;
    unsigned ahead=0;
    while(!a->goals[(change+ahead)%length]) ++ahead;
    float reach[5]={0}, next[5];
    reach[a->goals[(change+ahead)%length]-1]=1;
    for(unsigned step=0;step<ahead;step++) {
        for(unsigned i=0;i<5;i++) {
            next[i]=0;
            for(unsigned j=0;j<5;j++) next[i]+=p[i][j]*reach[j];
        }
        for(unsigned i=0;i<5;i++) reach[i]=next[i];
    }
    float total=0;
    for(unsigned j=0;j<5;j++) {
        reach[j]*=p[m->chord][j];
        total+=reach[j];
    }
    m->harmony_rng+=0x9e3779b9u;
    float draw=(tempo_random(m->harmony_rng)>>8)*(total/16777216.f);
    unsigned last=0;
    for(unsigned j=0;j<5;j++) if(reach[j]>0) {
        last=j;
        if(draw<reach[j]) return j;
        draw-=reach[j];
    }
    return last; /* floating point rounding at the upper endpoint */
}

static uint8_t bass_pitch(const Music *m,const Arrangement *a,const Phrase *phrase,unsigned beat) {
    unsigned pitch=roots[m->family][m->chord];
    if(a->bass_style==1) {
        if(beat==4)pitch+=12; else if(beat==3 || beat==7) {
            unsigned tones=masks[m->family][m->chord];
            for(int fifth=6;fifth<=8;fifth++)
                if(tones & (1u<<((pitch+fifth)%12))) {pitch+=fifth;break;}
        }
    } else if(a->bass_style==2) {
        if(beat%2) {
            for(int i=3;i<12;i++) if(masks[m->family][m->chord]&(1u<<((pitch+i)%12))) {pitch+=i;break;}
        } else if(beat==4)pitch+=12;
    } else if(beat==4 && phrase->octave_lift) pitch+=12;
    return pitch;
}

/* The entire lower line is known when the upper line is planned. Keep it
   separate from the delay buffer, which is overwritten as the bar plays. */
static void prepare_duet(Music *m,const Arrangement *a,const Phrase *phrase,unsigned bar) {
    if(phrase->duet) {
        const Duet *duet=phrase->duet;
        if(!(bar%2)) {
            m->rhythm_rng+=0x9e3779b9u;
            m->rhythm_pair=tempo_random(m->rhythm_rng)%duet->count;
        }
        RhythmPair pair=duet->pairs[m->rhythm_pair];
        Rhythm top=bar%2?pair.sparse:pair.busy;
        Rhythm bottom=bar%2?pair.busy:pair.sparse;
        m->bass_ties=a->bass_style==OCTAVE_CANON?m->lead_ties:bottom.ties;
        m->lead_mask=top.attacks;
        m->lead_ties=top.ties;
        m->bass_mask=bottom.attacks;
    }
    if(a->bass_style==OCTAVE_CANON) {
        memcpy(m->lower,m->canon,sizeof(m->lower));
    } else {
        for(unsigned k=0;k<8;k++) {
            if(k && (m->bass_ties & (1u<<k))) m->lower[k]=m->lower[k-1];
            else m->lower[k]=(m->bass_mask & (1u<<k))?bass_pitch(m,a,phrase,k):0;
        }
    }
}

/* Use the same preference in backward planning and forward sampling.
   A soft penalty still allows a required cadence to win. */
static float motion_weight(const VoiceWeights *rules,int from,int to,int low_from,int low_to) {
    if(!low_from || !low_to) return 1.f;
    int direction=(to-from)*(low_to-low_from);
    if(direction<0) return rules->contrary;
    if(!direction) return 1.f;
    int first=abs(from-low_from)%12, second=abs(to-low_to)%12;
    if(first==second && (first==0 || first==7)) return rules->parallel_perfect;
    return rules->similar;
}

/* Identical edge weights for backward planning and forward sampling. */
static float note_weight(const Arrangement *a,int from,int to) {
    int interval=abs(from-to);
    if(interval>a->leap) return 0;
    if(!interval) return a->repeats ? bias(a->repeats) : 0;
    return interval<=2 ? bias(a->steps) : 1.f;
}

/* In a round the complete answering voice is known before planning a bar.
   Prefer thirds and sixths. Leave room for passing tones and fixed cadences. */
static float interval_weight(const VoiceWeights *rules,int upper,int lower,int beat) {
    if(!lower) return 1.f;
    int gap=upper-lower;
    return gap<rules->separation ? rules->too_close : rules->intervals[beat%2][gap%12];
}

static void plan_notes(Music *m,const Arrangement *a,unsigned attacks,unsigned goal) {
    const uint8_t *scale=scales[m->family];
    unsigned chord=masks[m->family][m->chord];
    unsigned target=roots[m->family][m->chord]%12;
    for(unsigned n=1;n<goal;n++) {
        do { target=(target+1)%12; } while(!(chord & (1u<<target)));
    }
    const VoiceWeights *rules=phrases[m->genre][m->generator].weights;
    int next=-1;
    for(int beat=7;beat>=0;beat--) {
        if(!(attacks & (1u<<beat))) continue;
        for(int i=0;i<18;i++) {
            float count=0;
            int legal=(beat%4 && a->kind!=ARPEGGIO) || (chord & (1u<<(scale[i]%12)));
            if(legal && next<0) count=(!goal || scale[i]%12==target);
            else if(legal) {
                for(int j=0;j<18;j++) {
                    float w=note_weight(a,scale[i],scale[j]);
                    if(rules && w) w*=motion_weight(rules,scale[i],scale[j],m->lower[beat],m->lower[next]);
                    count+=w*m->paths[next][j];
                }
            }
            if(rules) {
                count*=interval_weight(rules,scale[i],m->lower[beat],beat);
                for(int k=beat+1;k<8 && (m->lead_ties & (1u<<k));k++)
                    count*=interval_weight(rules,scale[i],m->lower[k],k);
            }
            m->paths[beat][i]=count;
        }
        next=beat;
    }
}

/* Bias viable routes toward the generator's own contour. At the bar
   boundary prefer a small move, allowing a leap for a sparse pickup. */
static int choose_note(Music *m,const Arrangement *a,unsigned beat,int desired,int first) {
    const uint8_t *scale=scales[m->family];
    const VoiceWeights *rules=phrases[m->genre][m->generator].weights;
    float weights[18],total=0;
    int last=0;
    for(int i=0;i<18;i++) {
        int d=abs(desired-i);
        float w=(float)m->paths[beat][i]/(1+d*d);
        if(m->last_attack>=0) {
            float edge=note_weight(a,scale[m->last_attack],scale[i]);
            w*=first && !edge ? 0.015f : edge;
            if(rules && m->prior_lower) w*=motion_weight(rules,scale[m->last_attack],scale[i],
                                                m->prior_lower,m->lower[beat]);
            /* Compare joint arrivals too, even after intervening solo notes. */
            if(rules && m->shared_lower && m->lower[beat] && !(m->bass_ties & (1u<<beat)))
                w*=motion_weight(rules,m->shared_upper,scale[i],m->shared_lower,m->lower[beat]);
        }
        weights[i]=w;
        total+=w;
    }
    m->melody_rng+=0x9e3779b9u;
    float draw=(tempo_random(m->melody_rng)>>8)*(total/16777216.f);
    for(int i=0;i<18;i++) if(weights[i]>0) {
        last=i;
        if(draw<weights[i]) return i;
        draw-=weights[i];
    }
    return last;
}

/* Solve the complete subject first. Reuse the canon buffer for scale
   indices and the melody planner's scratch space for bass path costs. */
static void solve_parts(Music *m,const Arrangement *a,unsigned bar,unsigned attacks,const SongSection *part) {
    const uint8_t *scale=scales[m->family];
    unsigned chord=masks[m->family][m->chord];
    const BassCosts *rules=phrases[m->genre][m->generator].costs;
    int weave=a->bass_style==COMPLETE_TRIADS;
    int previous_bass=m->lower[7];
    int previous_top=m->last_attack<0 ? 0 : scale[m->last_attack];
    int top[8];
    memset(m->lower,0,sizeof(m->lower));
    int first=1, heard=previous_top;
    for(int k=0;k<8;k++) {
        if(attacks & (1u<<k)) {
            int target=weave ? a->center+steps[motion_next(&m->motion)]
                             : theme_target(m,a,bar,k,part,attacks);
            int i=choose_note(m,a,k,target,first);
            m->canon[k]=i;
            m->last_attack=i;
            heard=scale[i];
            first=0;
        }
        top[k]=heard;
    }

    /* In the invention the bass steps into the subject's rests. In the
       weave each bass note has to fit BOTH notes above it. */
    unsigned pulse=m->bass_mask | (weave ? 0 : (~attacks & 255u)) | 1u;
    m->bass_ties=(uint8_t)~pulse;
    /* Each harmony is a triad. Two octaves give six candidates, with
       all three pitch classes below even the lowest subject note. */
    int tones[6],n=0;
    for(int pitch=36;pitch<60;pitch++)
        if(chord & (1u<<(pitch%12))) tones[n++]=pitch;
    uint8_t parent[8][6];
    int prev=-1, winner=0;
    for(int k=0;k<8;k++) {
        if(!(pulse & (1u<<k))) continue;
        int end=k+1;
        while(end<8 && !(pulse & (1u<<end))) end++;
        float cheapest=1e9f;
        for(int i=0;i<n;i++) {
            int low=tones[i];
            float *cost=&m->paths[k][i];
            *cost=1e9f;
            int legal=1;
            for(int t=k;t<end;t++) if(attacks & (1u<<t)) {
                int gap=top[t]-low;
                if(gap<rules->separation || (weave && gap%12==0)) legal=0;
            }
            if(!legal) continue;
            /* A seeded preference for register and inversion lets the
               same subject admit different answers on different passes. */
            m->rhythm_rng+=0x9e3779b9u;
            int local=abs(low-rules->centre)/2 + tempo_random(m->rhythm_rng)%(rules->variation+1u);
            if(attacks & (1u<<k)) local+=rules->intervals[(top[k]-low)%12];
            for(int j=0;j<(prev<0 ? 1 : n);j++) {
                int from=prev<0 ? previous_bass : tones[j];
                int upper=prev<0 ? previous_top : top[prev];
                float path=prev<0 ? 0 : m->paths[prev][j];
                if(path>=1e9f) continue;
                int move=0;
                if(from) {
                    int leap=abs(low-from);
                    move=leap + (leap>rules->leap_after ? rules->leap : 0);
                    if(!leap) move+=rules->repeat;
                    if(upper && top[k] && (top[k]-upper)*(low-from)>0) {
                        int gap=abs(upper-from)%12;
                        move+=rules->similar;
                        if((gap==0 || gap==7) && gap==abs(top[k]-low)%12) move+=rules->parallel_perfect;
                    }
                }
                if(path+move+local<*cost) {
                    *cost=path+move+local;
                    parent[k][i]=j;
                }
            }
            if(*cost<cheapest) { cheapest=*cost; winner=i; }
        }
        prev=k;
    }
    for(int k=7;k>=0;k--) {
        m->lower[k]=tones[winner];
        if(pulse & (1u<<k)) winner=parent[k][winner];
    }
}

MusicEvent music_next(Music *m) {
    const Arrangement *a=&arrangements[m->genre][m->generator];
    const uint8_t *scale=scales[m->family];
    uint32_t tick=m->tick++, bar=tick/8; unsigned beat=tick%8;
    const Phrase *phrase=&phrases[m->genre][m->generator];
    if(phrase->permutations) {
        const PermutationPlan *plan=phrase->permutations;
        unsigned spacing=plan->bells+plan->gap;
        unsigned row=(tick/spacing)%plan->rows, place=tick%spacing;
        MusicEvent event={0};
        event.tick=tick;
        event.melody=plan->notes[0];
        event.bass=plan->notes[plan->bells-1];
        if(place<plan->bells) {
            unsigned bell=(m->permutation_path[row]>>(3*place))&7u;
            event.melody=plan->notes[bell];
            event.bass_on=bell==plan->bells-1;
            event.melody_on=!event.bass_on;
        }
        return event;
    }
    if(beat==0 && (bar%m->chord_bars)==0) {
        if(tick) m->chord=next_chord(m,a,bar/m->chord_bars);
    }
    if(tick%64==0) {
        m->section=sections_next(&m->section_stream);
        if(tick && a->kind==MOTIF) m->motif[(tick/64+a->shape)%8]=(int8_t)steps[motion_next(&m->motion)];
    }
    unsigned sectionMask=m->section==0?0xff:(m->section==1?0xdb:0x99);
    if(!beat && (phrase->duet || a->bass_style==OCTAVE_CANON)) prepare_duet(m,a,phrase,bar);
    if(phrase->duet) sectionMask=0xff;
    unsigned local_bar=bar%phrase->bars;
    if(phrase->entries) {
        sectionMask=phrase->entries[local_bar].attacks;
        m->lead_ties=phrase->entries[local_bar].ties;
    }
    if(!beat && m->layout) enter_bar(m,phrase->song,bar);
    const SongSection *part=m->part;
    unsigned attacks=m->lead_mask & sectionMask;
    if(part) {
        attacks=m->lead_mask;
        unsigned shift=part->shift;
        attacks=((attacks<<shift)|(attacks>>(8-shift)))&255;
        attacks=(attacks|part->add)&part->keep;
        unsigned keep=part->attacks;
        if(part->build && keep>1u+m->part_bar) keep=1u+m->part_bar;
        if(keep<8) {
            unsigned rest=attacks;
            while(keep-- && rest) rest&=rest-1;
            attacks^=rest;
        }
    }
    unsigned goal=a->notes[bar%8];
    /* Preserve a written attack if section thinning removed every note. */
    if(goal && !attacks) attacks=m->lead_mask & (0u-m->lead_mask);
    int solved=a->bass_style==CONTRARY_ANSWER || a->bass_style==COMPLETE_TRIADS;
    if(a->bass_style==COMPLETE_TRIADS) attacks=255;
    int plan=solved || goal || a->all_bars || a->bass_style==OCTAVE_CANON || phrase->duet;
    if(plan && !beat) {
        plan_notes(m,a,attacks,goal);
        if(solved) solve_parts(m,a,bar,attacks,part);
    }
    int desired;
    if(solved) desired=a->center;
    else if(a->kind==FLOW) {
        desired=m->pitch_index+steps[motion_next(&m->motion)];
    } else if(a->kind==MOTIF) {
        unsigned pos=(beat+a->shape)%8;
        if((bar/2)%2)pos=7-pos;
        int shift=(int)((bar/4)%3)-1;
        desired=(int)a->center+m->motif[pos]+shift;
    } else {
        static const uint8_t patterns[4][8]={
          {0,3,6,3,0,4,7,4},{0,5,3,7,3,5,1,6},
          {0,2,5,7,5,2,6,3},{0,6,3,1,5,2,7,4}
        };
        desired=5+patterns[a->shape%4][beat]+(m->section==1?1:0);
    }
    if(phrase->contour || phrase->figures) {
        int note;
        if(phrase->figures) {
            const Figures *f=phrase->figures;
            unsigned part_index=(bar/f->bars_per_part)%strlen(m->figure_form);
            unsigned line=m->line[m->figure_form[part_index]=='B'];
            unsigned row=f->order[line*phrase->bars+local_bar];
            note=f->bars[row][beat];
        } else note=phrase->contour[8*local_bar+beat];
        /* 127 leaves the shared generator's pitch in place. */
        if(note!=127) {
            desired=a->center+note;
            switch(phrase->variation) {
                case 1: desired+=m->motif[bar%8]; break;
                case 2: desired+=m->motif[beat%4]; break;
                case 3: desired+=m->motif[(bar/4)%8]/2; break;
                case 4: desired+=m->motif[beat]/2; break;
                case 5: desired+=m->motif[bar%8]/2; break;
                case 6: desired+=m->motif[(bar/2)%8]/2; break;
            }
        }
    }
    if(part && !solved) desired=theme_target(m,a,bar,beat,part,attacks);
    if(desired<0)desired=0;if(desired>17)desired=17;
    int best=desired;
    if((!solved || !(attacks & (1u<<beat))) && (beat==0 || beat==4 || a->kind==ARPEGGIO)) {
        int distance=100;
        for(int i=0;i<18;i++) {
            int jump=abs((int)scale[i]-(int)scale[(int)m->pitch_index]);
            int d=abs(i-desired);
            if((masks[m->family][m->chord]&(1u<<(scale[i]%12))) && (a->kind==ARPEGGIO || jump<=7) && d<distance) {best=i;distance=d;}
        }
    }
    if(solved) {
        if(attacks & (1u<<beat)) best=m->canon[beat];
    } else if(attacks & (1u<<beat)) {
        if(plan) best=choose_note(m,a,beat,desired,!(attacks & ((1u<<beat)-1)));
        m->last_attack=(int8_t)best;
        m->prior_lower=m->lower[beat];
        if(m->lower[beat] && !(m->bass_ties & (1u<<beat))) {
            m->shared_upper=scale[best];
            m->shared_lower=m->lower[beat];
        }
    }
    if(m->lead_ties & (1u<<beat)) best=m->last_attack;
    m->pitch_index=(int8_t)best;
    MusicEvent e={tick,m->chord,m->section,scale[best],roots[m->family][m->chord],1,1,0,0,0,0};
    e.lead_tie=(m->lead_ties>>beat)&1;
    e.bass_tie=(m->bass_ties>>beat)&1;
    e.lead_link=(m->lead_ties>>(beat+1))&1;
    e.bass_link=(m->bass_ties>>(beat+1))&1;
    e.melody_on=((attacks & (1u<<beat))!=0);
    e.bass_on=((m->bass_mask & (1u<<beat))!=0);
    if(solved) {
        e.bass=m->lower[beat];
        e.bass_on=!e.bass_tie;
    } else if(a->bass_style==OCTAVE_CANON) {
        e.bass_on=m->lower[beat]!=0 && !e.bass_tie;
        if(m->lower[beat]) e.bass=m->lower[beat];
        m->canon[beat]=(e.melody_on || e.lead_tie) ? e.melody-12 : 0;
    } else if(e.bass_tie) e.bass=m->lower[beat];
    else e.bass=bass_pitch(m,a,phrase,beat);
    if(phrase->runs) {
        unsigned answer=bar%2;
        unsigned phrase_index=(bar/2)%8;
        unsigned pattern=3*answer+(m->motif[phrase_index]+3+m->section)%3;
        /* Natural minor, Dorian and Phrygian all start on F or F# in
           the pitch table. Locate the root by pitch class, then walk up. */
        unsigned root=roots[m->family][m->chord], index=0;
        while(index<7 && scale[index]%12!=root%12) ++index;
        unsigned degree=phrase->runs[pattern][beat];
        e.bass=root+scale[index+degree]-scale[index];
        if(answer && beat==7 && bar%4==3) e.bass_on=0;
        if(!answer && beat!=7) e.melody_on=0;
    }
    if(part && part->bass==BASS_OFF) e.bass_on=e.bass_link=e.bass_tie=0;
    if(part && part->bass==BASS_ROOTS && !m->pulse)
        e.bass=roots[m->family][m->chord];
    if(part && beat==7) {
        unsigned mask=m->layout->count_attacks ? attacks : m->lead_mask;
        m->part_pos=(m->part_pos+__builtin_popcount(mask)+part->rotate)%part->length;
    }
    if(phrase->song && phrase->song->lead_pitch_classes) {
        unsigned root=roots[m->family][0]%12;
        unsigned relative=phrase->song->lead_pitch_classes;
        unsigned allowed=((relative<<root)|(relative>>(12-root)))&0xfffu;
        unsigned chord=allowed & masks[m->family][m->chord];
        if(chord && (beat%4==0 || a->kind==ARPEGGIO)) allowed=chord;
        unsigned desired_note=e.melody;
        if(!(allowed & (1u<<(desired_note%12)))) {
            for(unsigned distance=1;distance<=6;distance++) {
                if(allowed & (1u<<((desired_note-distance)%12))) {
                    e.melody=desired_note-distance;
                    break;
                }
                if(allowed & (1u<<((desired_note+distance)%12))) {
                    e.melody=desired_note+distance;
                    break;
                }
            }
        }
    }
    e.melody+=m->transpose;
    e.bass+=m->transpose;
    return e;
}


/* Two separate bass gates per eighth, including odd-length eighths. */
unsigned music_pulse(const Music *m,unsigned tick,unsigned offset,unsigned frames,int *note,int *gate) {
 unsigned half=frames/2;
 unsigned start=offset<half?0:half;
 unsigned end=start?frames:half;
 unsigned release=start+(end-start)*3/4;
 char symbol=start?'o':'r';
 if(m->pulse) {
  symbol=m->pulse[(tick%8)*2+(start!=0)];
  if(m->part->bass==BASS_ROOTS) symbol=start?'.':'r';
  if(m->part->bass==BASS_DOUBLE) symbol=start?'o':'r';
 }
 if(symbol=='o') *note+=12;
 if(symbol=='.') { *gate=0; return end; }
 *gate=offset<release;
 return *gate?release:end;
}
