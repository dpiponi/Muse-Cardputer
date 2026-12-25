#pragma once
#include "../../compact_c/music.h"

/* Hold the last sounding pitch across the space between attacks. */
typedef struct { uint8_t lead, bass; } FilmNotes;
static inline void film_notes(FilmNotes *held, MusicEvent *e, unsigned variant) {
    if(e->melody_on) held->lead=e->melody;
    if(e->bass_on) held->bass=e->bass;
    e->melody=held->lead;
    e->bass=held->bass;
    if(variant==1 && e->tick%32<30) e->melody_on=1;
    if(variant!=0) e->bass_on=1;
}
