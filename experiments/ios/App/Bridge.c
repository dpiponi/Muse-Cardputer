#include "Bridge.h"
#include <AudioToolbox/AudioToolbox.h>
#include <stdio.h>
#include "player.h"

// The UI and output blocks share the main dispatch queue. No concurrent
// writes to the single-instance patches, even while changing scores.
static AudioQueueRef outputQueue;
static OSStatus enqueueError;

int genreCount(void) { return menuCount; }
const char *genreTitle(int index) { return music_genre_name(menuGenres[index]); }
const char *scoreTitle(int index, int variant) {
    Music candidate;
    music_init_genre_variant(&candidate, 1, menuGenres[index], variant);
    return music_generator_name(&candidate);
}

void selectScore(int index, int variant, uint32_t newSeed) {
    genre = menuGenres[index];
    seed = newSeed;
    startScore(variant);
}

const char *songDetails(void) {
    static char details[256];
    snprintf(details, sizeof details, "%s   /   %u BPM\n%s   +   %s",
             music_mode_name(&music), music_bpm(&music), chosen.lead->name, chosen.bass->name);
    return details;
}
const char *fxTitle(void) { return effectLabel(); }
int fxAvailable(void) { return plan->noise || effects.available; }
void toggleFX(void) { playerKey('e', 0); }
void mixBass(int value) { bassLevel = value; }

static void fill(AudioQueueRef queue, AudioQueueBufferRef buffer) {
    if (queue != outputQueue || enqueueError) return;
    renderBlock();
    buffer->mAudioDataByteSize = sizeof audio[0];
    memcpy(buffer->mAudioData, audio[slot], sizeof audio[0]);
    enqueueError = AudioQueueEnqueueBuffer(queue, buffer, 0, NULL);
}

void closeMuse(void) {
    if (outputQueue) AudioQueueDispose(outputQueue, true);
    outputQueue = NULL;
    enqueueError = 0;
}

int museOutputError(void) { return enqueueError; }

int gainMuse(float gain) {
    return outputQueue ? AudioQueueSetParameter(outputQueue, kAudioQueueParam_Volume, gain) : 0;
}

int pauseMuse(void) {
    return outputQueue ? AudioQueuePause(outputQueue) : 0;
}

int playMuse(float gain) {
    if (enqueueError) closeMuse();
    OSStatus status = 0;
    if (!outputQueue) {
        AudioStreamBasicDescription format = {
            .mSampleRate = RATE, .mFormatID = kAudioFormatLinearPCM,
            .mFormatFlags = kAudioFormatFlagIsSignedInteger | kAudioFormatFlagIsPacked,
            .mBytesPerPacket = 2, .mFramesPerPacket = 1, .mBytesPerFrame = 2,
            .mChannelsPerFrame = 1, .mBitsPerChannel = 16
        };
        status = AudioQueueNewOutputWithDispatchQueue(&outputQueue, &format, 0,
            dispatch_get_main_queue(), ^(AudioQueueRef queue, AudioQueueBufferRef buffer) {
                fill(queue, buffer);
            });
        for (int i = 0; i < 4 && !status; ++i) {
            AudioQueueBufferRef buffer;
            status = AudioQueueAllocateBuffer(outputQueue, sizeof audio[0], &buffer);
            if (!status) {
                fill(outputQueue, buffer);
                status = enqueueError;
            }
        }
    }
    if (!status) status = gainMuse(gain);
    if (!status) status = AudioQueueStart(outputQueue, NULL);
    if (status) closeMuse();
    return status;
}
