# Build an instrument by ear

From the Muse project root, use Python 3.10+ and a C compiler.

```sh
python3 tools/instrument.py --new keys.mood
python3 tools/instrument.py keys.mood
python3 tools/instrument.py keys.mood --set Shine=0.2 --notes 48 55 60 67 -o soft.wav
python3 tools/instrument.py --modules
```

Listen to keys.wav and soft.wav. The second take has less of the bright
strike. Both previews use the generated C at 48 kHz and normalize the peak
for listening. Compare the printed dry peaks when adjusting levels.
Use `--check` to render and check for silence or invalid samples without
saving audio. The preview uses knob defaults unless you override them.
Overrides last one audition.

## Start with one sound

Replace the contents of keys.mood with this simple voice.

```python
title("Round tone")
tone = audio_sin(freq=pitch, sync=0)
env = adsr(gate=gate, attack=0.01, decay=0.2, sustain=0.6, release=0.25)
output(tone * env)
```

Read the patch from top to bottom. The player supplies pitch and gate.
Pitch is zero at middle C and increases by 0.1 per octave. Gate is 1
while the key is held and 0 after release. The envelope controls volume.
Attack, decay and release use seconds, and sustain is a level.
Try raising attack to 0.3 for a slow swell.

To add an octave, replace the output line with these three lines.

```python
air = knob("Air", default=0.25, minimum=0.1, maximum=0.45)
upper = audio_sin(freq=transpose(pitch, 12), sync=0)
output((tone + air * upper) * env * 0.6)
```

Use a negative interval to go down. Change 12 to 12.08 to detune the
upper voice slightly. For a separate envelope on that oscillator, see
[Glass keys](../examples/starter/glass.mood).

Each assignment creates a knob or a module. Give every module input by
name. Use earlier signals, numbers, +, - and * inside inputs or output.
For modules with multiple outputs select one by name, such as seq.trigger.
The compiler parses this small language without running Python in a patch.

## Play it in a song

Create a score with `python3 tools/song.py --new tune.py`. Edit its
Performance settings to include this line.

```python
    voices=("keys.mood", "berlin_school_bass_2"),
```

Run `python3 tools/song.py tune.py --bars 8 --seed 47`. Paths are relative
to the score. Try putting the same patch in both slots. Each voice gets
its own state. You can also use paths in other_pairs.

Muse varies up to 16 knobs per instrument within their ranges from the
song seed. Use a number directly for a fixed setting. Keep ranges musical
at both extremes. Song playback calibrates gain using a reference phrase
and includes the score's effects. A solo preview is dry.

Local previews leave the installed players alone. A [registered score](../generators/README.md)
can use the same files when rebuilding either C target. Additional
oscillators and filters cost time per sample, so test demanding patches
on the device. You can also [design drums and route effects](../generators/README.md#design-a-kit-and-route-effects).

## Make a drum hit

Save this as snap.mood. A short burst of noise supplies the wires and a
pitched oscillator supplies the shell.

```python
title("Snap")
wires = white_noise(level=0.3)
shell = audio_sin(freq=transpose(pitch, -6), sync=0)
shape = adsr(gate=gate, attack=0, decay=0.01, sustain=1, release=0.045)
output((wires + 0.2 * shell) * shape)
```

Run `python3 tools/instrument.py snap.mood --hit` to hear snap.wav.
Each hit starts a fresh patch at middle C with a gate lasting 256 samples
(5.33 ms). Use release to set how long it rings. A new hit on the same
part replaces the previous hit. The player fades out the last 256 samples
of the half-second budget. Set the level in the patch or Groove using
the printed dry peak as a guide. Solo WAVs are normalized, song hits aren't.
See the [Relay kit](../generators/kits) for examples with seeded knobs.


## Process sound with a patch

A drum or instrument receives pitch and gate. An effect receives `input`,
the current mono sample. It runs continuously while enabled. Module state
persists between samples and resets when the rack restarts. Knobs work the
same way as instrument knobs. Here is a simple high-pass effect.

```python
title("Thin air")
low = one_pole(signal=input, amount=0.06)
output(input - low)
```

Compare the [brush](../examples/drums/brush.mood) with and without the
[radio filter](../examples/drums/radio.mood). Run from the project root.

```sh
python3 tools/instrument.py examples/drums/brush.mood --hit -o dry.wav
python3 tools/instrument.py examples/drums/brush.mood --hit --through examples/drums/radio.mood -o radio.wav
python3 tools/song.py examples/drums/short_wave.py --bars 8 --seed 47
```

The solo previews use defaults for the effect and normalize each WAV.
The score uses seeded controls and preserves relative levels.
[Short Wave](../examples/drums/short_wave.py) processes the entire drum
part before echo. Edit its order or route to hear the difference.

## Write a low-level module

A .mood patch connects building blocks. A .msl file defines a building
block. **Only install trusted .msl files**. Their bodies compile to native
code on your Mac and device. Muse discovers lowercase module names in
`moodler/modules` automatically on the next tool run.

```sh
python3 tools/module.py --new my_filter
python3 tools/module.py my_filter
python3 tools/instrument.py --modules
```

The first command creates `moodler/modules/my_filter.msl` without overwriting
anything. The second checks the generated C syntax and prints an example
call. Replace `one_pole` with `my_filter` in a copy of radio.mood and
audition it using the commands above. The [starter](modules/one_pole.msl)
is a complete filter.

```c
double result;

void init() {
    result = 0;
}

void exec(in sample signal, in control amount, out sample result) {
    double speed = clamp(0.0, 1.0, amount);
    result += speed * (signal - result);
}
```

* Declare persistent state above init, one field per line. Each instance
  gets its own state. Declare each output as a field and initialize it.
  Keep input names distinct from fields. Locals inside exec last one sample.
* Write init for resets and exec for one sample at 48 kHz. The compiler
  translates double to float. The constant dt is one sample in seconds.
  Use fixed-size storage and bounded work. Avoid allocation and I/O in exec.
* Name ports with `in sample`, `in control` and `out sample`. Supply all
  inputs by name when calling the module. For multiple outputs select
  each with a dot, such as `filter.low`.
* Syntax checking cannot catch runaway feedback or CPU overload. Audition
  quietly, inspect peaks, and check continuous playback on the device.

### Fixed vowel resonances

[Choir Ah](../examples/starter/choir.mood) uses one glottal pulse source
and three parallel filters. Articulation scales the movement of the first two
resonances around the sustained vowel. Use 0 for a stationary vowel, 0.25
(the default) for a soft entrance, or 1 for the original full jaw motion.
The breath envelope and vibrato remain independent of this setting.
Compare isolated notes with
`python3 tools/instrument.py examples/starter/choir.mood --notes 55 --set Articulation=0 -o renders/steady.wav`
and repeat with `Articulation=1` and a different output path.
Try adjusting Vibrato to change the fractional pitch excursion (0.009 is
about 16 cents). The glottal module clamps pitch to 50–800 Hz, rate to
0–12 Hz and depth to 0–0.03. It updates pitch every 32 samples.
Each filter can also shape a single oscillator or noise.

```python
wave = soft_saw(freq=pitch)
body = formant(signal=wave, center=760, width=130)
output(body * gate)
```

At 48 kHz the filter accepts centers of 100–5000 Hz and approximate
bandwidths of 30–1000 Hz. Both inputs are clamped. Tuning is approximate,
especially at the top of the range. Keep the centers fixed as pitch changes
to preserve the vowel. The patch is a single playable voice and requires no samples.

### Liljencrants–Fant voice source

[LF Choir Ah](../examples/starter/lf_choir.mood) uses the same vowel filters
as Choir Ah. The patch exposes Effort, Breathiness, Jitter, Vibrato and
Articulation. Breathiness sets the noise level before the filters. Jitter
changes pitch once per period, while Vibrato changes it smoothly.
Use the module in any patch with

```python
tone = lf(freq=pitch, effort=0.55, rate=5.1, depth=0.009, jitter=0.002)
output(tone * gate)
```

Effort goes from relaxed (0, Rd 2.3) to pressed (1, Rd 0.5).
The oscillator clamps pitch to 50–800 Hz, vibrato rate to 0–12 Hz,
fractional vibrato depth to 0–0.03 and fractional jitter to 0–0.02.
Pitch and effort update every 32 frames at 48 kHz. The oscillator interpolates
both phase and effort. It switches tables at 320 Hz of base pitch, so an
audible change is possible during slides across that boundary.

`make prepare` runs [build_lf.py](../tools/build_lf.py) to solve the LF
return slope and zero-area conditions offline. The generated C tables
are checked in for standalone use. Two banks of 16 signed 16-bit shapes
use 24 KiB total. The low bank retains 64 harmonics and the high bank 24.
This limits aliasing but interpolation and modulation can still add images.

### Connected pitches and changing vowels

[Cathedral alto](../generators/sacred/alto.mood) and
[tenor](../generators/sacred/tenor.mood) share two reusable controls.

```python
line = phrase_pitch(freq=pitch, gate=gate, glide_ms=9, gap_ms=78)
center = sweep4(rate=0.08, start=0, a=820, b=540, c=385, d=595)
```

Use line as the oscillator pitch. During release it holds the last sounding
pitch. After a gap longer than gap_ms it starts directly at the new pitch.
Otherwise it glides with a one-pole time constant of glide_ms. Both times
are limited to 0–1000 ms at 48 kHz. Zero glide disables smoothing.

Use center as a formant frequency. Sweep4 moves smoothly from a to b to c
to d and back to a, updating every 32 samples. Rate is cycles per second
(0–10), and start is an offset in turns (0–1). Match these settings across
several filters to move their resonances together.

### Four-operator FM

Try the [electric piano](../examples/starter/fm_piano.mood) or
[metallic bass](../examples/starter/fm_bass.mood). Both are standalone
patches. The piano mixes two modulator/carrier pairs. The bass feeds three
operators into a stack and adds an independent low oscillator.

```python
index = adsr(gate=gate, attack=0.002, decay=0.23, sustain=0.12, release=0.04)
modulator = fm(freq=pitch, ratio=2, cents=0, fixed_hz=0, mod=0, feedback=0.1)
carrier = fm(freq=pitch, ratio=1, cents=0, fixed_hz=0, mod=modulator * index * 2, feedback=0)
amp = adsr(gate=gate, attack=0.004, decay=0.55, sustain=0.18, release=0.09)
output(carrier * amp * 0.5)
```

The mod input adds a phase offset in radians. Double the index to increase
brightness. Add two operator outputs into mod for parallel modulation.
Feedback scales the mean of the previous two samples of the same operator.
Positive fixed_hz overrides pitch, ratio and cents. Otherwise the operator
multiplies the detuned pitch frequency by ratio. Phase runs through rests.
Use an external amplitude envelope on each audible carrier.

Frequency is clamped to 0–22000 Hz at 48 kHz. Combined phase modulation
is limited to ±128 radians. High ratios, deep modulation or strong feedback
can alias. Use mod for audio-rate movement to avoid repeated pitch conversions.
Every operator shares a 2050-byte sine table generated by tools/build_fm.py.

For the Cardputer timing build, run this from the project root after make prepare.

```sh
python3 tools/patch_bench.py examples/starter/fm_piano.mood examples/starter/fm_bass.mood
```

Follow the [benchmark instructions](../experiments/cardputer_adv/README.md#compare-two-patches-on-the-cardputer)
using these patches as A and B. At 240 MHz the default controls averaged
795 and 804 microseconds per 256 frames respectively on one Cardputer ADV.

### FM bells, brass and marimba

* [Bell Glass](../examples/starter/fm_bell.mood) uses one modulator to
  excite three carriers. Split cents controls the beating of the lower pair.
* [Aperture Brass](../examples/starter/fm_brass.mood) adds two modulators
  into a single carrier. Swell controls how soon the buzz reaches full depth.
* [Rosewood](../examples/starter/fm_marimba.mood) uses two operators and a
  brief noise burst. Try raising Mallet to bring out the upper modes.

The bell and marimba use a one-shot envelope. For example,
`ring = strike_env(trigger=gate, attack=0.002, decay=4.8)` reaches full
level in 2 ms and falls by 60 dB over 4.8 seconds. Attack is clamped to
one sample through one second at 48 kHz. Decay is clamped to 1 ms through
20 seconds. The module reads the controls on each positive gate edge.
Release leaves the decay running. The next trigger attacks from the current
level and reuses the oscillator, so separate strikes cannot ring independently.
Use phrase_pitch with zero glide to keep the last pitch through rests.

To hear a short key press and the entire decay, run

```sh
python3 tools/instrument.py examples/starter/fm_bell.mood --notes 64 --hold 0.1 --tail 6 -o renders/fm-bell.wav
```

Hold sets the duration of each key press and tail sets the recording time
after the final release. Both are in seconds, up to 30. Drum hits retain
their fixed half-second duration.
