#ifndef COMPACT_MUSIC_H
#define COMPACT_MUSIC_H
#include <stdint.h>
#include "motion.h"
#include "sections.h"

enum { BASS_NORMAL, BASS_ROOTS, BASS_DOUBLE, BASS_OFF };
enum { DRUMS_FULL, DRUMS_KICK, DRUMS_OFF };
enum { MUSIC_MAX_PERMUTATION_ROWS=32 };
typedef struct {
    uint8_t bars, length, order[8];
    int8_t direction, offset;
    uint8_t rotate, descend, keep, add, shift, attacks, build, bass, drums;
    float distortion;
    const char *picking;
} SongSection;
typedef struct {
    const char *label;
    uint16_t bars;
    const uint8_t *order;
    uint8_t count_attacks;
} SongForm;

typedef struct {
    float paths[8][18];
    uint32_t melody_rng;
    int8_t last_attack;
    uint32_t harmony_rng; motion_stream motion; sections_stream section_stream;
    uint32_t tick; uint8_t chord, section, genre, family, bpm, generator, lead_mask, bass_mask;
    int8_t pitch_index, motif[8];
    uint32_t rhythm_rng;
    uint8_t canon[8], lower[8]; /* Pitches including tied notes, zero for a rest. */
    uint8_t lead_ties, bass_ties, prior_lower, rhythm_pair, shared_upper, shared_lower;
    uint8_t theme[8], chord_bars, voice_pair;
    int8_t transpose;
    uint8_t line[2];
    const SongForm *layout;
    const SongSection *part;
    uint8_t part_bar, part_pos;
    const char *form, *pulse, *figure_form;
    char mode_label[28];
    uint32_t permutation_path[MUSIC_MAX_PERMUTATION_ROWS];
} Music;
typedef struct {
    uint32_t tick; uint8_t chord, section, melody, bass, melody_on, bass_on;
    uint8_t lead_tie, bass_tie, lead_link, bass_link;
} MusicEvent;
#include "genre_count.h"
enum { MUSIC_TRANCE=0, MUSIC_SYNTHWAVE=1, MUSIC_DARKSYNTH=2, MUSIC_ELECTRO_FUNK=3, MUSIC_POP=4, MUSIC_SEVENTIES=5, MUSIC_CHIPTUNE=6, MUSIC_BERLIN_SCHOOL=7, MUSIC_AMBIENT=8, MUSIC_PROGRESSIVE_TECHNO=9, MUSIC_BIG_BEAT=10, MUSIC_IDM=11, MUSIC_INDUSTRIAL=12, MUSIC_EXPERIMENTAL=13, MUSIC_NOISE=14, MUSIC_HIP_HOP=15, MUSIC_DUB=16, MUSIC_PSYCH_FUSION=17, MUSIC_BAROQUE=18, MUSIC_PERCUSSION=19, MUSIC_FILM=20, MUSIC_MINIMAL=21, MUSIC_THRASH_METAL=22, MUSIC_FOLK=23, MUSIC_SACRED=24, MUSIC_POST_PUNK=25, MUSIC_SPACE_ROCK=26, MUSIC_GOTH=27 };
enum { MUSIC_PROG_ROCK=28, MUSIC_JUNGLE=29, MUSIC_SPACE_ROCK_REVIVAL=30, MUSIC_RADIOPHONIC=31 };
enum { MUSIC_SPACE_DISCO=32, MUSIC_SYNTH_PROG=33, MUSIC_WEIGHTLESS=34 };
void music_init(Music *m, uint32_t seed);
void music_init_genre(Music *m, uint32_t seed, uint8_t genre);
void music_init_genre_variant(Music *m, uint32_t seed, uint8_t genre, uint8_t generator);
int music_is_octave_canon(const Music *m);
int music_uses_permutation_rows(const Music *m);
const char *music_generator_name(const Music *m);
const char *music_genre_name(uint8_t genre);
unsigned music_genre_bpm(uint8_t genre); /* Nominal genre tempo. */
void music_voicing(const Music *m,int seventh,uint8_t notes[3]);
unsigned music_chord_root(const Music *m);
unsigned music_bpm(const Music *m); /* Seed-selected tempo. */
const char *music_mode_name(const Music *m);
unsigned music_pulse(const Music *m,unsigned tick,unsigned offset,unsigned frames,int *note,int *gate);
MusicEvent music_next(Music *m);
#endif
