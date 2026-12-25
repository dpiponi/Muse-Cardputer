#ifndef MUSE_BRIDGE_H
#define MUSE_BRIDGE_H
#include <stdint.h>
int genreCount(void);
const char *genreTitle(int index);
const char *scoreTitle(int index, int variant);
void selectScore(int index, int variant, uint32_t newSeed);
const char *songDetails(void);
const char *fxTitle(void);
int fxAvailable(void);
void toggleFX(void);
void mixBass(int value);
int playMuse(float gain);
int gainMuse(float gain);
int pauseMuse(void);
void closeMuse(void);
int museOutputError(void);
#endif
