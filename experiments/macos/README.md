# Standalone Muse for macOS

In the exported folder, run `make -B` with the Xcode Command Line Tools,
then run `./muse` in Terminal. Press keys
directly without Return. The screen shows the genre, generator, key, tempo,
patches, effects, levels and seed.

| Keys | Action |
| --- | --- |
| P / N | Previous / next genre |
| G | Next generator with the current seed |
| S | Fresh seed with the current generator |
| R | Fresh seed and automatic generator selection |
| E | Toggle effects, or the interference layer in Noise |
| 1 / 2 | Lower / raise player volume |
| 3 / 4 | Lower / raise bass level |
| M | Export the current composition from bar one as a MIDI file |
| Q or Ctrl-C | Quit on macOS |

The Mac player runs as a native executable using AudioToolbox and
CoreFoundation. It needs no Python, external patches or connected device
at runtime. The speaker, amplification and audio latency differ by platform.
`./muse --check-audio` tests the audio queue with silent buffers.

## Edit in Logic Pro

Press M to write `Generator-Seed.mid` in the working directory. Muse
reconstructs the piece from its seed, starting at the beginning. It writes
one Song cycle or 32 bars for scores without a Song. It leaves playback
running and refuses to overwrite an existing file.

For a chosen length run `./muse --midi "Octave Canon" 1110369863 32 canon.mid`.
Use 1–512 bars or 0 for the automatic length. The generator name is the
one shown in the player, including spaces.

In Logic Pro choose File > Open and select the MIDI file. The format 1
file includes tempo, track names, Song section markers, lead and bass
on channels 1 and 2 and percussion on channel 10 when present. Each
pitched track starts with a General MIDI program suggestion. Logic can
substitute sounds. Use the track names to choose alternatives. The
export follows note gates, subdivisions and picking patterns. Moodler
timbre, FX, continuous pitch modulation, sample chops, noise layers and
live mixer changes are outside this note export.
