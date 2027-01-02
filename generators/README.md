# Writing music for Muse

## From a blank file to a WAV

Run these from the project root. The preview builds in a temporary directory
and leaves your Mac player, catalogue and Cardputer alone. Scores are Python
programs, so only run files you trust.

```sh
python3 tools/song.py --new my_song.py
python3 tools/song.py my_song.py --check
python3 tools/song.py my_song.py --seed 47 93 --bars 32
python3 tools/song.py --voices
```

The last command lists instrument IDs. The two WAVs appear beside the score.
Repeating a render replaces that WAV. For a separate take, use one seed
and `-o take2.wav`. You can audition an existing score the same way.

```sh
python3 tools/song.py generators/baroque/counter_melody.py --seed 1110369863 -o canon.wav
```

### First edits to try

1. Open [the starter](../examples/starter/first_song.py) or your new copy.
   Change `tempo` to `(104, 104)` and `keys` to `("D",)`. The trailing
   comma keeps a single choice in a tuple. Repeat a mode three times to fix it.
2. Set `rhythms=(score.lead,)`, then edit `lead`. Each eight-character
   line takes one bar. A dot leaves space. In a Song, the theme advances on
   attacks. A drum line is independent of the lead.
3. Replace the `theme=` line inside `Song(...)` with
   `theme=WrittenTheme((0, 2, 4, 5, 4, (2, 3), 1, 0)),`.
   The tonic is 0, the next scale note is 1, and the octave is 7. The seed
   picks the sixth note from two choices. Use one number at every position
   for a fixed subject. These are **targets**. Section changes, chord rules
   and cadences can still change the notes you hear.
4. Set `forms=("ABLD",)` and listen for 32 bars. Each letter lasts eight
   bars. For a shorter experiment, delete the entire `source = Song(...)`
   block. The score and performance alone make a working generator.
5. Keep the seed fixed while swapping a lead or bass from `--voices`.
   Use a fixed pair to reproduce the instruments when moving to the menu.
   Random banks also use the catalogue slot when choosing instruments.

Only [adding a genre](#add-a-genre) requires three scripts. To put one
score in your own build, copy it into an existing genre package with a
Python module name and replace one filename in its `CATALOG` row. Keep the
old file if you want to switch back. Run `make check-macos` or `make cardputer`.

## Choose a note source

A script has a `score` for the core arrangement and a `performance` for
tempo, instruments, drums, and effects. Add one optional `source` to
choose how it builds phrases.

| Source | Use it for |
| --- | --- |
| `source = Song(...)` | A theme with keys, rhythms, and named sections |
| `source = Figures(...)` | A choice of written lines, shaped by `contour(bar, step, line)` |
| `source = PermutationRows(...)` | Fixed pitches that appear once per row, as in Change Ringing |

With no source, Muse uses the arrangement's melody, motif, or arpeggio
approach. Existing scores can still use `song`, `figures`, or
`permutation_rows` as the binding name.

## Arrange a song with named sections

[Red Shift](darksynth/red_shift.py) uses a four-bar introduction, an
eight-bar hook, a mirrored answer and a breakdown. To try the idea in
the starter, put this above `source = Song(...)`.

```python
from muse.sections import Section, theme, fragment, invert, transpose, kick_only

intro = Section("Intro", bars=4, melody=fragment(theme, 3),
                attacks=2, drums=kick_only)
verse = Section("Verse", bars=8)
breakdown = Section("Break", bars=4, drums="off", bass="off", build=True)
finale = Section("Finale", bars=8, melody=transpose(invert(theme), 4),
                 add="..x...x.", distortion=1.4)
```

Replace the `forms=` line **inside Song** with the following.

```python
    forms=((intro, verse, breakdown, finale), (verse, intro, verse, finale)),
```

For just one form, write `forms=((intro, verse, finale),),`. The seed
chooses a sequence and repeats it. Each section resets the hook position.
The chord progression and eight-bar cadence clock keep going. Reusing
a section shares its settings. It does not replay recorded audio.

Use `lead_pitch_classes=(0, 3, 5, 7, 10)` on a Song to keep the lead in
minor pentatonic. The numbers are semitone offsets from the song's tonic.
On strong beats the player prefers pitches shared with the current chord.

* `theme` refers to the hook produced by this song's Theme or WrittenTheme.
  `fragment(theme, 3)` loops its first three positions. `reverse(theme)`
  reverses note order. `invert(theme, pivot=2)` reflects degrees around 2.
  `transpose(theme, 4)` adds four scale steps. These are targets for the
  melody solver. The usual harmony and cadence constraints still apply.
* `shift=1` rotates the attack rhythm one eighth later. `add` inserts
  attacks, then `keep` filters them. Both take eight characters. `attacks=2`
  caps attacks per bar. `build=True` starts with one and allows one more
  each bar. A cadence can restore an attack to an otherwise empty bar.
* Bass options are `"normal"`, `"roots"`, `"off"` and `"double"`.
  Double requires a pulse bass like Red Shift's. It alternates root and
  upper octave in sixteenths. Roots simplifies a pulse to ordinary eighths.
* Drums can be `"full"`, `"kick"` or `"off"`. A kick-only passage is
  silent for a kit with no kick. `distortion` from 1 (bypass) to 8 drives
  a soft clipper on the lead before its effects.
* A section lasts 1–255 bars. A form contains up to 32 sections.
  Existing letter strings still work as shorthand for eight-bar parts.
  See [the section vocabulary](../muse/sections.py) for the definitions.

### Pick a guitar riff

[Iron Oath](thrash_metal/iron_oath.py) uses `Section("Gallop", picking="mgx.mgsx")`.
Each of the eight characters covers one eighth note. The player keeps
the melody clock running underneath the picking pattern.

| Stroke | Sound |
| --- | --- |
| `x` | Play the generated melody attack, if present |
| `t` | Pick that melody attack twice |
| `m` | Short muted chord root |
| `g` | Two muted roots |
| `s` | Muted root then melody |
| `6` | A tritone above the low root |
| `.` | Rest |

The root strokes are independent of the melody mask. The Thrash Metal
patches play them in E2–Eb3 and use a gated post-amp EQ. Negative mids
scoop the sound. Positive mids with wah sweep the filter on each attack.

## More examples

Start with [Dark drive](goth/dark_drive.py) for a simple score,
[Tidal clock](film/tidal_clock.py) for a changing theme or
[Cuttings](hip_hop/cuttings.py) for percussion and sample chopping.

Each file needs two definitions. `score` describes the musical rules for the
shared melody, motif or arpeggio generator. `performance` chooses the sound
and how to play it. See the [constraint guide](../README.md#writing-a-generator-score)
and the [performance options](../muse/performance.py).

## Try a different sound

Keep a score's existing `score = generator(...)` and replace its performance
with this example. It gives the same music a swung rhythm, two contrasting
voices and an occasional echo.

```python
from muse.performance import Effects, Performance

performance = Performance(
    tempo=(88, 106),
    modes=("dorian", "minor", "phrygian"),
    voices=("ambient_lead_1", "hip_hop_bass_0"),
    drums="pattern",
    kick= "x.....x....x....",
    snare="....x.......x...",
    hats= "x.x.x.x.x.x.x.x.",
    swing=58,
    effects=Effects(chorus=0.7, echo=0.4, reverb=1),
)
```

* Tempo limits are inclusive. The seed picks one of three modes. Repeat
  a mode to give it more weight.
* Use `voices=("glass.mood", "hip_hop_bass_0")` to load a [custom instrument](../moodler/README.md)
  beside the score. Either or both slots can use files.
* A pair selects two patches. A bank such as `voices="goth"` lets the seed
  choose lead and bass independently from three of each. Patch identifiers
  match files in [patches](../experiments/cardputer_adv/patches).
  `goth_lead_0` means `goth/lead.mood` and `goth_lead_1` means
  `goth/lead_1.mood`. A fixed pair only needs the two referenced files.
* With `drums="pattern"`, lines have 16 sixteenths per bar. Each `x` plays a hit. Swing gives
  the first sixteenth of each pair its percentage of the time. At 50 they
  are even. Optional `kick_fill` and `snare_fill` add hits every fourth bar
  with a seeded starting offset. For longer patterns see below.
* Effect probabilities range from 0 to 1. The seed makes each choice once
  per performance. Choose chorus or phaser. `echo_mix` and `reverb_mix`
  override seeded levels when positive.
  `reverb_decay=.90` extends the reverb tail using the same buffer.
  Import `EchoBend` from `muse.performance` and set
  `bend=EchoBend(amount=-.16, every=8)` to shorten a tempo-synced delay by
  16% over the penultimate beat of every eighth bar, then glide back over
  the last beat. Shortening bends the echoes up. A positive amount
  lengthens the delay and bends them down first.
* `chops` spans 16 **eighths**. The first dot records a slice. Later dots
  play live, `f` replays forward, `r` reverses and `t` repeats the first third.
  Tape, chopping and echo share one buffer. Tape supplies its own chorus
  and reverb. With `tape=True`, use `tape_seconds=(6.5, 10.5)` to pick a
  free-running delay by seed, or `tape_seconds=(8, 8)` for a fixed
  loop. The allowed range is 0.1 to 24 seconds. Set `tape_feedback=(.89, .93)`
  to keep more of the previous pass. Tape and tape echo use feedback ranges
  up to .95.
* `hold="legato"` connects notes. `hold="pedal"` sustains the bass.
  `dynamics=Swell(rise=14, fall=2, floor=.48)` builds over 14 bars and
  recedes over two. Import `Swell` from `muse.performance`. For a constant
  gain use a number, as in [Far Beacon](film/far_beacon.py).

## Add sustained chords

Import `Pad` from `muse.performance` and add a line inside Performance.

```python
    pad=Pad("afterglow.mood", level=.079, voicing="seventh", bars="xxxxxx.x"),
```

The player runs three independent copies of the patch. At each bar it
chooses a nearby inversion of the current chord within MIDI notes 48–72.
Use `triad` for all three chord tones or `seventh` for root, third and the
seventh from the scale. Each x sounds for one bar. A dot releases the keys.
Patterns repeat after 8, 16 or 32 bars. Consecutive x marks keep the gate
open, so use a sustaining oscillator patch. The pad mixes dry before
master effects and follows drum ducking. Level is gain per voice. Start
low and check render load on the Cardputer. Logic receives a separate pad
track with a warm pad program suggestion.

See [Night melody](synthwave/night_melody.py) and [Afterglow](synthwave/afterglow.mood).
The [snare](synthwave/stadium.mood) also demonstrates `trigger_window`,
a gate that opens on a rising edge for a duration in seconds. Its fade
occupies the end of that duration.

## Share instruments across styles

Keep your usual `voices` setting. Add either or both lines below inside
`Performance` to suggest alternatives. This example comes from [Cuttings](hip_hop/cuttings.py).

```python
    borrow_leads=("experimental_lead_2", "ambient_lead_1"),
    borrow_basses=("../ambient/deep_water.mood", "ambient_bass_2"),
```

Give up to three distinct names per role. Include the trailing comma for
a single choice, as in `borrow_basses=("post_punk_bass_1",)`.
About 40% of seeds keep the original selection. The rest choose one
entry from the combined list, so the other instrument stays familiar.
A borrowed voice uses its own calibrated gain. Its controls vary with
the seed. The composition, effects and drum part use the same rules as
before. Leave both lists empty to keep the old selection for every seed.

## Design a kit and route effects

See [Dub](dub/README.md) for timed echo sends, feedback rides, repeat filtering, long loops and spring reverb.

Pass these settings to Performance. This example expects
[snap.mood](../moodler/README.md#make-a-drum-hit) beside your score.

```python
from muse.performance import Groove, Effects

beat = Groove(kick="x...x...", snare="..x..ox.", hats="oxoxoxox",
              snare_patch="snap.mood", ghost_level=.35, mix=.65)
room = Effects(route="drums", order=("reverb", "echo"),
               reverb=1, reverb_mix=.4, echo=.8, echo_mix=.3,
               feedback=(.32, .56), mix=.75)
# Inside Performance use drums=beat, effects=room
```

* Groove accepts `kick_patch`, `snare_patch` and `hat_patch` independently.
  Omit a path to use that part's built-in voice. The built-in kick's
  sweep setting only applies to that voice. Ghost notes, ducking and
  section mutes work with custom voices. For a reusable kit, pass `kit=Kit(snare="snap.mood")`
  to Performance. Import Kit from muse.performance. Kit overrides the named
  Groove slots and leaves all other parts alone.
* Groove, Breakbeat and `drums="pattern"` accept kick, snare and hat.
  Metal also accepts steel. FramePattern accepts centre and rim. The rhythm
  writer schedules each hit and supplies its level. The patch supplies the sound.
* Add `patch="radio.mood"` to Effects to process the incoming audio in Moodler.
  It runs first by default. To put it after echo use
  `Effects(route="drums", echo=1, patch="radio.mood", order=("echo", "patch"))`.
  One custom stage can contain multiple modules. It shares the rack's mix
  and bypass. Tape keeps its own dedicated rack.
  See [Short Wave](../examples/drums/short_wave.py) and the
  [low-level module guide](../moodler/README.md#write-a-low-level-module).
* One rack processes `lead` (default), `bass`, `drums` or `master`.
  Set `mix` from 0 (dry) to 1 (full rack). The echo and reverb stages
  already include the original sound. Rack tails can continue over rests.
* List each enabled effect once in signal order. Without an order the
  sequence is saturation, tremolo, chorus or phaser, echo, reverb.
  Effect probabilities still apply. Here the room always plays and
  80% of seeds also echo its output. Feedback selects one value per seed
  between the two endpoints, up to .95. Equal endpoints fix the value.
* [Static Relay](eighties_pop/static_relay.py) uses three custom hits.
  Try `python3 tools/song.py generators/eighties_pop/static_relay.py --seed 1 --bars 8`.
  Change route to drums and render again with the same seed to compare.

## Write a drum part

[Shared rhythms](rhythms.py) contains the Goth, trance and disco parts.
Use `from generators import rhythms` and pass `drums=rhythms.disco` to
`Performance`, or write a part in the score itself.

```python
from muse.performance import Groove, FramePattern

# Each string is one, two or four bars of eighth notes.
stomp = Groove(
    kick="x...x..." "x...x..x",
    snare="..x...x." "..x..ox.",
    hats="oxoxoxox",
    sweep=82, mix=.65,
)

hornpipe = FramePattern(centre="x...x...", rim="..x...x.", lilt=1.25)
```

Pass `drums=stomp` or `drums=hornpipe`. Each line repeats independently.
Use `x` for a hit, `.` for silence, and `o` for a soft snare or hat.
Adjust `kick_level`, `snare_level`, `ghost_level`, `hat_level` and `soft_hat`
between 0 and 1. Set `duck=True` to dip the instruments on each kick.
For frame drums, lilt 1.25 gives the two eighths 125% and 75% of their
usual duration, including the melody. A value of 1 keeps them even.

The compiler stores identical parts once. The player reads a bit for each
stroke.

### Short loops and shifting beats

[Fault Lattice](idm/fault_lattice.py) uses a 7-step hat loop against an
11-step kick and a 13-step snare. You can borrow that technique anywhere.

```python
from muse.performance import Breakbeat, Hit

drums = Breakbeat(hits=(
    Hit("kick", (0, 16), .85),
    Hit("hat", (2, 5), .1, cycle=7, rotate="seed"),
    Hit("snare", (8, 24), .8),
    Hit("snare", (28, 29, 30, 31), .18, ramp=.12, every=2),
))
```

Pass this part to `Performance` with `drums=drums`. Steps start at zero
and last one thirty-second note. A cycle defaults to 32 steps. Shorter
cycles run across bar lines. Rotate by `"seed"` once per song or by
`"phrase"` every `phrase_bars` bars (default 2). A hit with `every=2`
plays in bars 2, 4, 6 and so on. The ramp adds the specified amount for
each step since the first listed position. Later hits override earlier
ones on the same drum.

With `chance="step"`, the seed selects a subset of positions each phrase.
With `chance="phrase"`, a whole rule switches on or off. The paired
conditions `"early"` and `"late"` are mutually exclusive. See
[Pinwheel](idm/pinwheel.py) for a kick that switches positions.
[Sun Print](idm/sun_print.py) adds pitch drift with `wow` and `flutter`.

### Give the drums a form

`Breakbeat.form` repeats a sequence of named sections. Each visit to a
section chooses one of its phrases using the song seed. A phrase is a
tuple of the same `Hit` rules used above.

```python
from muse.performance import Breakbeat, DrumSection, Hit

call = DrumSection("Call", bars=2, phrases=(
    (Hit("kick", (0, 10, 16), .8),),
    (Hit("kick", (0, 12, 22), .75),),
))
reply = DrumSection("Reply", bars=1, phrases=(
    (Hit("snare", (6, 14, 24), .6),),
))
drums = Breakbeat(
    hits=(Hit("hat", (0, 8, 16, 24), .25),),
    form=(call, reply),
)
```

The backing `hits` play across the whole form. Section rhythms start
counting steps and bars at their own entrance, and their hits take
precedence when they play the same lane at the same step. Use an empty
phrase tuple for a section with backing alone, or omit backing by passing
`hits=()`. [Taiko Procession](percussion/taiko_procession.py) uses this
with a small supporting drum, deeper calls, rim replies, and a closing cue.
Its original phrases follow the template approach in
[Compose By Number](https://taiko.la/sites/default/files/compose_by_number_workbook_draft_121126.pdf#page=3).

### Metal percussion

[Live Wire](industrial/live_wire.py) combines three 16-step lines named
`kick`, `snare` and `steel` with `drums=Metal(frequency=667.2)`.
Frequency is in Hz. Use `rotate=True` to shift the steel line each bar.
Adjust the kick sweep, ring level, per-sample decay and `fill_every`
in bars. For more variation replace `steel` with 2 to 16 two-bar
`steel_phrases` as in [Drop Hammer](industrial/drop_hammer.py).
An uppercase X gives a full hit, a lowercase x gives a lighter tap.
The player draws each phrase once before reshuffling.

## Write a block of permutation rows

[Change Ringing](percussion/change_ringing.py) uses `PermutationRows`
to give each bell one strike per row. Supply three to six MIDI notes in
rounds order. A change is a tuple of one-based places, where place 1
swaps the first and second notes. Swaps in the same change cannot overlap.
Set the number of distinct rows (up to 32) and the gap after each row in
eighth notes. For example, `changes=((1,), (2,), (1, 3))` is valid on
four bells. The lowest-numbered end of the list starts the row, and the
last note in the list plays through the bass patch.

The player searches for a closed block when the score starts, with a fixed
budget. If the search runs out of work, it uses the block validated at build
time. The block repeats from rounds, and this row source supplies the notes
and gates directly.

## Write a phrase

Add either function at module scope. Both receive zero-based positions.
The compiler samples them for 16 bars by default. Set `bars` in Performance
to 1, 2, 4, 8, 16 or 32. No Python runs on the device.

```python
def entries(bar):
    # Allow only the first half of every fourth bar.
    return "xxxx...." if bar % 4 == 3 else "xxxxxxxx"


def contour(bar, step):
    # Suggest a rising line and let the engine answer it.
    if bar % 2:
        return None
    return (0, 1, 2, 4, 3, 4, 5, 7)[step]
```

`entries` filters the eight lead steps in place of the default section
thinning. A required cadence can restore an attack. `contour` supplies
a target in scale steps relative to the score's center, from −17 to 17.
Harmony and melody constraints still apply. Set `variation="slow"`
to add a seeded motif offset every four bars.

## Add a genre

1. Create a folder under `generators/` with an empty `__init__.py` and
   three named score files. Copying existing scores is a good starting point.
2. Append a row to `CATALOG` in [registry.py](registry.py). For example,
   `("tidal", "Tidal", 96, ("ebb", "flow", "foam")),` uses the files
   `ebb.py`, `flow.py` and `foam.py`. The number is the nominal BPM for
   display and queries. Each performance sets its actual range.
3. From the project root, rebuild the tables, patches and firmware.

```sh
python3 experiments/compact_c/build.py
python3 experiments/cardputer_adv/prepare_instruments.py
cd experiments/cardputer_adv
pio run
```

The first two commands also run as part of `python3 tools/check_c.py`.
The portable WAV demo uses the score with a fixed demo instrument pair.
The Cardputer uses the full performance. Brand new synthesis primitives,
effects or real-time composition algorithms still require engine work.

## Give each seed a song

[Motor City](seventies/motor_city.py) uses the optional `Song` and `Theme`
definitions in [muse/song.py](../muse/song.py). The build works backwards
from legal endings to rule out dead ends. The device chooses one path through
those 57 bytes of masks and remembers the eight notes. No list of melodies
is stored. The hook guides pitches, so strong beats and written cadences
can still adjust the notes you hear.

* Write theme degrees from 0 (tonic) to 7 (octave). `leap_at` counts notes
  from one. The leap sizes and `max_step` use scale steps in either direction.
* Supply keys, chord lengths of one or two bars, eight-step lead rhythms,
  sixteen-step octave pulses and forms. Repeating a choice gives it extra
  weight. A pulse uses `r` for root, `o` for upper octave and `.` for silence.
* Each letter of a form lasts eight bars. A states the hook, B plays it
  backwards and inverted with a displaced rhythm, L raises and thickens the
  line and D strips the bass to roots and leaves room in the lead. The form
  repeats while the chord solver and phrase variations keep running.
  R rotates the hook by one position per bar. V inverts it and steps down
  over four bars. C brings in one more written attack per bar. F repeats
  a three-note fragment with at most two written attacks per bar.
* Leave out `pulses` to keep the score’s normal bass and any Euclidean
  variation. For a sixteenth-note pulse use `pulse_bass=True` with a root
  bass on all eight steps. With written chord destinations, keep
  `chord_lengths=(score.chord_every,)` so the changes stay aligned.
  Song supplies its own contour and entries. Set `center` near the tonic
  register you want. The original lead and chord duration serve as defaults
  when the song definition is removed.
* To select paired instruments, set `voices` to one fixed pair and
  `other_pairs` to two more. This works on any score. `mix_level` trims the
  final mix including drums, with 1 for full level.

On the Cardputer, **S** keeps the current generator and picks a fresh seed.
**G** cycles generators with the same seed. **R** lets the seed pick a
generator within the genre.

To compare seeds on a Mac after rebuilding the tables and instruments, run
`python3 experiments/cardputer_adv/render.py 18 1 1 2 3 --bars 16`.
The first two numbers select the genre and score. The remaining numbers are
seeds. WAVs go in `experiments/cardputer_adv/renders/`. This renderer shares
the device's mixer, patches, drums and effects. The physical speaker and
its volume control are outside the render.

## Vary a handwritten phrase

See [Ion Tide](seventies/ion_tide.py) and [Folding Light](minimalism/folding_light.py).
Use `Figures` when the shape of a phrase is important. Each seed picks two
different eight-note lines from a small collection. It keeps those lines for
the whole performance and follows a repeating form such as AABA. Keys, lead
rhythms and bass rhythms are chosen independently. The original score still
supplies the chord timing, note destinations and bass movement.

Define `figures = Figures(...)` at module level and give `contour(bar, step, line)`
a third argument. It receives one tuple of scale offsets at build time.
The compiler stores each distinct bar only once. The player selects the
appropriate bar using the current line and position within the phrase.
The existing `entries(bar)` can still thin out the chosen lead rhythm.

`bars_per_part` sets the duration of each letter. The bar counter continues
across line changes. In Folding Light each letter spans the complete 16-bar
growth and contraction of the cell. In Cellar Tape the bell figure can change
every two bars. Choose either Figures or Song for a score.

## Let two voices trade the foreground

See [Octave Canon](baroque/counter_melody.py), [Step Sequence](berlin_school/step_sequence.py)
and [Pulse Arps](chiptune/pulse_arps.py). Add a module-level rhythm plan
to a plain score using the following pattern.

```python
from muse.arrangement import Counterpoint

counterpoint = Counterpoint(pairs=(
    ("xxxxxxxx", "x---x-x."),
    ("xxx.xxxx", "x-x-x---"),
))
```

Every two bars the seed selects a pair. The top line plays the busy bar
and then the quieter bar. The lower line takes the opposite role using
the score's bass pitches. With `bass_part="octave canon"`, the lower line
instead rests for the first bar and copies the entire preceding upper
bar down an octave, including its rests and note lengths.

Each character lasts an eighth. Use `x` for an attack, `-` to continue
the previous note without retriggering, and `.` for a rest. Ties stay
within a bar. The first rhythm needs more attacks than the second.
This replaces the normal rhythm masks and section thinning. Use it
without Song, Figures, entries, or playback options that override note gates.

The planner favours opposite motion and consonance against the sounding
lower line. Parallel perfect fifths and octaves receive a penalty. These
are preferences so a written cadence can still take priority.

## Sustain a melody note

In [Shadow Melody](goth/shadow_melody.py), `entries(bar)` writes
`".xx..x--"` for the returning call. The two short notes repeat a pitch.
The sixth step starts the held note and the two hyphens extend it without
a new attack. Every selectable lead rhythm must include the start of each
held note. Ties stay inside one bar.

## Solve a lower voice against a whole bar

[Two-Part Invention](baroque/baroque_motif.py) sets `bass_part="contrary answer"`.
Give it a motif with a Song theme. Write anchor attacks in `bass` and
`bass_variation`. The lower voice also enters on the downbeat and in gaps
in the subject. It holds between attacks. The solver favours opposite
motion and short leaps, and penalises parallel fifths and octaves.

[Triad Weave](baroque/broken_chords.py) sets `bass_part="complete triads"`.
Use an arpeggio with `lead="xxxxxxxx"` and `bass="x.x.x.x."`. Each pair
of different upper chord tones leaves one chord tone for the bass. The
solver chooses its octave in the context of the whole bar.

Both solve the upper line first. For each possible bass note, the C player
remembers the cheapest route to that note, then traces a route back from
the last attack. Sounding voices must stay at least three semitones apart.
A seeded cost varies the choice of route. All pitches are planned before
the first attack, without keeping a catalogue of possible bars.

### Tune the relationship between voices

Set `voice_leading` at module scope alongside `score`. Both classes live
in `muse.arrangement`. They use different scales because the solvers make
different decisions.

* With a known lower part, [Octave Canon](baroque/counter_melody.py) uses
  `VoiceWeights`. A stationary voice has weight 1. Raising `contrary`
  makes opposite motion more likely. Lowering `parallel_perfect` makes
  parallel fifths and octaves less likely. These are soft preferences.
* With a known subject, [Two-Part Invention](baroque/baroque_motif.py)
  and [Triad Weave](baroque/broken_chords.py) use `BassCosts`. A semitone
  of travel costs one point. Additional costs discourage repeats, large
  leaps, similar motion and parallel perfect intervals. The cheapest
  complete route wins. Set `variation=0` to remove the seeded cost.
  The bass centre is a MIDI note before transposition. Separation is
  a hard minimum in semitones.
