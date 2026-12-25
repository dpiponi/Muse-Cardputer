# Compact C music experiment

This is an experiment in coordinating tiny Muse music models with Moodler
instruments. It builds the models and instrument C on the host; playback and
WAV writing run in C without Python. It is a gothic-flavored sketch, not a
complete genre engine.

```sh
python3 experiments/compact_c/build.py
experiments/compact_c/build/compact_music experiments/compact_c/renders/compact-goth.wav 32 83
```

Arguments are output WAV, bars (1–1024), and seed. The sample WAV is mono at 48 kHz, with a seed-selected goth tempo. `music_next` is independent of the WAV writer and can be
called indefinitely; only the demo renderer has a finite bar limit. Changing
the seed changes the deterministic sequence.

## How it works

The named scores in `generators/` compile to `build/arrangements.h`.
The registry converts three Muse harmony models to five-by-five probability
matrices (300 bytes of floats). Each score stores eight goal bytes.
The C player uses two five-element float vectors to condition moves on the
next goal. Motion and sections still use the regular Muse stream exporter.
See the main README for score syntax. This changes seeded progressions.

The core makes no dynamic allocations. The WAV demo has two
4,096-byte total audio buffers on its stack; those numbers do not include
Moodler voice state, code, math library, file I/O, or the C runtime. Generated
Moodler instruments currently use static state and are fixed at 48 kHz.
See the Cardputer project README for firmware memory usage; real-time CPU
timing has not been measured. The pulse of the music,
section lengths, and two voices are intentionally simple; this is not yet a
long-form composition system or proof of musical quality.

Build and run the long-run test after running `build.py`:

```sh
cc -std=c99 -O2 -I experiments/compact_c/build -I experiments/compact_c \
  experiments/compact_c/test_music.c experiments/compact_c/music.c \
  -o experiments/compact_c/build/test_music
experiments/compact_c/build/test_music
```

## Research notes

- [Engels, Chan and Tong, *Automatic Real-Time Music Generation for Games* (2015)](https://cdn.aaai.org/ojs/12775/12775-52-16292-1-2-20201228.pdf) describes real-time generation using Markov models and style changes. It supports investigating separated musical decisions, although its memory and timing costs are not ESP32 measurements.
- [Pachet and Roy, *Markov Constraints: Steerable Generation of Markov Sequences* (2011)](https://www.francoispachet.fr/markov-constraints-steerable-generation-of-markov-sequences/) combines Markov models with constraints such as a required final note. Relevant for cadences and phrase endings; its general constraint-solving method should not be assumed to fit a microcontroller without measurement.
- [Tovar-Henao, *Emergent Patterns: Music Generation through Markovian Feedback* (2024)](https://d2cq0goacowtde.cloudfront.net/papers/ICMC24_Tovar-Henao.pdf) explores feedback to balance novelty and persistent patterns. A small bounded motif buffer is a possible experiment inspired by this, not an implementation of the paper.
- [*Computational Creativity and Music Generation Systems: An Introduction to the State of the Art*](https://pmc.ncbi.nlm.nih.gov/articles/PMC7861321/) surveys hierarchical approaches that generate form, harmony, then melody; useful context for avoiding one enormous state space.
