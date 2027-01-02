# Muse for Cardputer ADV

[Player and controls](../../release/README.md) · [Release checklist](../../release/PUBLISH.md)

A continuous version of `experiments/compact_c` using the Cardputer ADV speaker.
Build the compact C experiment first (`python3 experiments/compact_c/build.py`),
then run `python3 experiments/cardputer_adv/prepare_instruments.py`, and run
`pio run` in this directory. PlatformIO installs the pinned M5 libraries listed in `platformio.ini`. To
upload, connect the Cardputer and run `pio run -t upload` from this directory;
if multiple devices are connected, pass `--upload-port` with the correct port.
The menu includes three new Space Rock scores in `generators/space_rock/`.
The original Space Rock scores, Post-punk, and Goth are archived under
`generators/retired/`. Their engine slots and shared patches remain available
for local renders. To restore a genre, move its folder back to `generators/`,
remove its `retired.` prefix in the registry, then rebuild.

Press R for a random genre and track, or S for a new seed with the same
generator. For local WAVs with the full
Cardputer mix, see [Give each seed a song](../../generators/README.md#give-each-seed-a-song).

Keys P and N select the previous or next genre; R starts a new variation of
the current genre. G cycles through its three composition generators while
keeping the same seed. Each score chooses its own tempo, instruments, mode
and effects. Genre changes and R generate a fresh seed
from ESP32 random data combined with the elapsed microsecond clock (the board
does not need a configured wall clock). Keys 1 and 2 adjust the speaker volume.
Keys 3 and 4 lower and raise bass from 0 to 150% in 10% increments.
The setting carries across genres until restart. The initial 100% uses
per-patch gains measured at build time by playing the same eight-note
rhythm at lead and bass pitches. Tape Garden has a separate drone mix.
Each [Python score](../../generators/README.md) can choose a fixed pair of
Moodler patches or select independently from a bank of three leads and three
basses. The display shows the selected pair. Audio uses three 2,048-sample buffers; the playback queue normally holds up to
two of them. Serial logging is disabled in the audio loop to avoid blocking
when no USB serial reader is connected.

Each lead and bass patch declares Moodler knobs for brightness, resonance,
and decay. Each new seed selects values independently within the patch’s
limits; the values are reproducible for the same genre and seed.

Goth selects A natural minor, A harmonic minor, or A Phrygian from its seed,
with chord choices matched to the selected mode. The display shows the mode.

Keys 3 and 4 lower and raise bass from 0 to 150% in 10% increments.
The setting carries across genres until restart. The initial 100% uses
per-patch gains measured at build time by playing the same eight-note
rhythm at lead and bass pitches. Tape Garden has a separate drone mix.
The active genres select among three seed-driven scales and matched chord sets,
including Dorian, Mixolydian, and Lydian options where appropriate. Each
eight-bar section begins on the selected tonal center; the mode is displayed.


The mono effect rack selects different combinations per seed. Depending on
the genre it can include chorus or phaser, tempo-synced echo, reverb, tremolo,
and soft saturation. Saturation can also affect the post-punk and trance
bass. Drive, mix, modulation rate, tremolo depth, echo feedback and reverb
mix vary within bounded ranges. E bypasses/restores the selected chain; an
empty chain is possible. The display uses Ch (chorus), Ph (phaser), Ec (echo),
Rv (reverb), Tr (tremolo), and Sat (saturation).

The effects use a shared chorus buffer and 16-bit delay/reverb buffers, about
60 KB in total. Check the PlatformIO build report for total static RAM.
No real-time timing measurement on the Cardputer is claimed by the host tests.

Trance uses a 128–144 BPM arpeggio, offbeat bass, and simple synthesized kick
and hi-hat in C. Its Moodler voices and effects are generated locally on
the device; the drums use a small dedicated oscillator and noise generator.

Darksynth occupies slot 2. Red Shift uses octave pulses, Dead Channel uses
held notes over a half-time beat, and Razor Grid uses syncopated stabs.
The previous Darkwave scores are archived in `generators/retired/darkwave`.

Goth uses a synthetic driving bass, a brighter electric-sounding lead, and a
simple drum-machine pattern. It is a stylistic sketch, not sampled guitar,
vocals, or an emulation of a specific recording.

[Berlin School](../../generators/berlin_school/README.md) uses long tape returns
in Open melody, dotted echoes in Evolving cell and seed-selected eighth or
dotted-eighth repeats in Step sequence.

Each genre chooses a BPM within its own range from the song seed. Timing,
tempo-synced effects and the displayed BPM use that same chosen value.

The generated
patches retain their own state, so adding patches consumes RAM as well as flash;
only the selected lead and bass render at a time.

Each genre has three named arrangements using distinct free-melody, evolving
motif and chord-sequence approaches, with separately compiled compact
Muse harmony models and genre-specific rhythms and bass rules.

In 80s pop (108–132 BPM), G switches the drum groove and voice pairing
along with the score. Static relay uses cold pulse and dark pulse, Chrome
bells uses glass lead and midnight bass, and Sky signal uses cutting saw
and picked bass. The seed varies patch controls, mode, effects and tempo.

IDM uses 96–128 BPM. G switches between Fault lattice (interlocking
7, 11 and 13 step percussion), Sun print (half-time groove and slow pitch
drift) and Pinwheel (broken kicks, ghost snares and 32nd-note rolls).
The scores in generators/idm set the notes and bass rhythms.
The shared drum sequencer in src/drum_sequencer.h handles subdivisions,
section phrases and pitch drift for any score that uses Breakbeat.

Film scores (72–96 BPM) uses three dedicated Moodler pairs. G switches
between Dead Letter (cimbalom and bass clarinet), Far beacon (legato flute and strings)
and Tidal clock (organ and pedal pipes with a 16-bar swell). All three
use reverb. The score scripts are in generators/film, with phrase shapes
in compact_c/music.c and sustained notes in src/film.h.

Minimalism (92–124 BPM) pairs Folding Light with pipe organ and soft bass,
Iron Dance with reed organ and plucked bass, and Still Water with bells and
sustained low strings. Each Python contour in generators/minimalism defines
16 bars of relative pitches. The build stores 384 bytes of offsets total.
The C player varies register and harmony and plans the written resolutions.

Industrial (112–136 BPM) has three drum machines. Edit the kick, snare
and steel lines in generators/industrial to change their sixteenth notes.
Drop Hammer plays in half time. Live Wire drives a four-on-the-floor kick.
Scrap Logic rotates the metal hits by one step each bar from a seeded offset.
The steel sound uses two ring-modulated oscillators. E bypasses the effects
rack including saturation but leaves the percussion playing.

Ambient / Tape Garden sends electric swells into a 16–24 second feedback
loop over a held drone. Its seed selects tape length and regeneration.
The loop stores 4-bit IMA ADPCM at 4 kHz in the ordinary echo's 48,000 bytes.
The live signal stays at 48 kHz. Feedback passes can acquire compression
noise as they fade. Edit tape_seconds in generators/ambient/tape_garden.py. The
32-bar entry pattern leaves gaps for old notes to fade. E bypasses the rack
and switching it back on starts with an empty loop.

Experimental (80–112 BPM) pairs Leaf Circuit with a moving FM index,
Prism Ladder with short resonant pulses, and Oxide Veil with detuned saws
and a sustained pedal. Edit entries(bar) and contour(bar, step) in the
three generators/experimental scripts to change the 16-bar cycles.

English folk uses Dorian, Mixolydian and major. Mill Green plays long-short
hornpipe pairs with a two-tone frame drum. Chalk Down sustains a reed and
bowed fifth without percussion. Field Study combines pitch wobble, a pulse
bass and displaced rim taps. The 16-bar scripts are in generators/english_folk.

Post-punk / Bass Hook pairs picked bass with cutting saw and a drum-machine
backbeat. The bass walks down an octave through the selected mode, using
passing notes between strong beats. Edit descents and answers in
generators/retired/post_punk/bass_hook.py. The other two scores retain seeded voices.

Noise pairs Black Salt with bells and low growl, Sun Bleed with shimmering
lead and strings, and Grid Fault with a glass sequence and pulse bass.
E fades the interference out or in while the underlying music, reverb and
noise clock continue. The Muse rule in generators/noise/__init__.py sets
one density per bar. Bars one and eight are clear and bar five is densest.
Sun Bleed reuses the inactive echo buffer for a degraded delay.

70s Synth changes tempo with G. Ion Tide (96–116 BPM) sweeps a resonant
six-stage phaser over a rotating saw sequence with echo. Motor City
(118–132 BPM) gates octave bass sixteenths against a disco beat. Solar
Crown (72–90 BPM) holds brass and low strings through longer phrases.
E switches the selected rack off and on.

Hip-hop is instrumental. G changes both the groove and the tempo.
Cellar Tape (72–84 BPM) uses detuned bells and triplet hat rolls.
Cold Aerial (136–144 BPM) leaves space between metallic calls and square
bass. Cuttings (82–96 BPM) delays the offbeat sixteenths and samples its
own keys into the unused echo buffer. E bypasses the edits and reverb.

## Guitar patches and render timing

Dark drive, Drop Hammer and Sky signal use the Moodler patches in
`patches/guitar`. Each rising gate plucks a fresh string. Sustain controls
decay in seconds and pickup sets the fractional tap position. Drop Hammer
mixes two strings a fifth apart before the amp. Drive and cabinet filtering
belong to the instrument, so E bypasses only the downstream effects.

Press H for help. Press T to show or hide average and worst render times since
the song started, as percentages of the 42.67 ms available for 2048 frames.
A peak over 100% means a block took longer than its playback duration.
Buffering can absorb occasional spikes. The timing excludes screen updates
and speaker queue management.

### Compare two patches on the Cardputer

From the repository root run `make prepare`, then `python3 tools/patch_bench.py`.
From this directory build with `pio run -e patch-bench`. Add `-t upload`
to install that build. Send a question mark over USB serial at 115200 baud.
The board reports elapsed microseconds per 256 frames at 48 kHz for A
(Choir Ah) and B (LF Choir Ah). Each gets 8 warm-up blocks and 240 timed
blocks at the same held pitch using default controls. Timing happens once
before player initialization. Neither the speaker nor the mixer participates.
The regular cardputer-adv environment omits the benchmark.

On macOS, from the project root use
`python3 tools/read_patch_bench.py /dev/cu.usbmodem31101` with your port
name to collect the timings without explicitly toggling DTR and RTS.
