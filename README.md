# Muse Music Box

<img src="release/cover.jpg" alt="Muse" width="240" align="right">

A pocket music generator for the **M5Stack Cardputer ADV**. Explore 24 genres
and 72 generators. Every note and sound is generated on the device.
No Wi-Fi or SD card required.

[Install and play](release/README.md) · [Edit a generator](generators/README.md) · [Build an instrument](moodler/README.md)

Press **R** for a random genre and track, or **H** for help. Use **P / N**
to browse genres, **G** to switch generators and **S** to try a fresh seed.
Start with **1 / 2** for volume.

The same C player also runs on [macOS](experiments/macos/README.md) and
has an [iOS prototype](experiments/ios/README.md).

Don't take the genre names too seriously! This is an experiment in what you can generate with short rules.

<br clear="right">

## Design your own instrument

[Make a Moodler patch](moodler/README.md), hear it on its own and use it
beside a score. Try `python3 tools/instrument.py examples/starter/glass.mood`.

## Design drums and effects

Try [Short Wave](examples/drums/short_wave.py), [write a C-like module](moodler/README.md#write-a-low-level-module)
or [assign a kit and route effects](generators/README.md#design-a-kit-and-route-effects).

## Write and hear your first song

Run these commands here with Python 3.10+ and a C compiler.

```sh
python3 tools/song.py --new my_song.py
python3 tools/song.py my_song.py --bars 32 --seed 47
```

Open `my_song-47.wav`. Edit the Python file and repeat the second command
to compare the same seed. See [the starter score](examples/starter/first_song.py)
and [the writing guide](generators/README.md) for the next steps.

## Play on macOS or build for the Cardputer ADV

Run these commands from the directory containing this Makefile. The two
targets use the same scores, Moodler patches, C mixer and key commands.

| Command | Result |
| --- | --- |
| `make macos` | Generate the standalone C project and build `build/macos/muse` |
| `make macos-source` | Generate only the Mac project (no Mac player link step) |
| `make run` | Build and play in Terminal |
| `make check-macos` | Build and exercise the full menu and controls offline |
| `make cardputer` | Build the Cardputer ADV firmware with PlatformIO without flashing |
| `make macos cardputer` | Generate scores and instruments once and build both targets |

Generation needs Python 3, make and a C compiler. On a Mac, install the
Xcode Command Line Tools. Only the Cardputer build needs PlatformIO.
After changing scores or patches, rerun the build from the project root.

To start the already-built player, run `./build/macos/muse` in Terminal.
It plays continuously through the current Mac audio output. Press keys
directly without Return. The screen shows the genre, generator, key, tempo,
patches, effects, levels and seed.

| Keys | Action |
| --- | --- |
| P / N | Previous / next genre |
| M | [Export MIDI for Logic Pro](experiments/macos/README.md#edit-in-logic-pro) on Mac |
| G | Next generator with the current seed |
| S | Fresh seed with the current generator |
| R | Random genre and track with a fresh seed |
| E | Toggle effects, or the interference layer in Noise |
| 1 / 2 | Lower / raise player volume |
| 3 / 4 | Lower / raise bass level |
| Q or Ctrl-C | Quit on macOS |

The Mac player runs as a native executable using AudioToolbox and
CoreFoundation. It needs no Python, external patches or connected device
at runtime. The speaker, amplification and audio latency differ by platform.
`./build/macos/muse --check-audio` tests the audio queue with silent buffers.

To rebuild elsewhere, copy the entire `build/macos` folder to another Mac
and run `make -B` inside it. The folder contains the generated C files,
headers, Moodler license and a standalone Makefile. Rebuild for the destination
CPU when moving between Apple silicon and Intel. Edit the originals in
`experiments/macos/`, `experiments/cardputer_adv/src/` and `generators/`
because regenerating the project overwrites generated sources.

## Project layout

- `muse/` — musical rules, performance generation, and C export.
- `moodler/` — the instrument-patch compiler, modules, and C audio support.
- `preview/` — local WAV rendering and mixing.
- `examples/canon/` — the original canon, perpetual and vault pieces.
- `examples/synthwave/`, `examples/goth/`, `examples/genres/` — local sketch generators.
- `generators/` — named, editable arrangement scores for each genre.
- `experiments/compact_c/` — a small C music engine and local WAV experiment.
- `experiments/cardputer_adv/` — the Cardputer application and instrument pools.
- `tests/` — core API and C export tests; example-specific tests live with their examples.

Muse is available under the [MIT license](LICENSE).
[Moodler](MOODLER-LICENSE.txt) and [firmware dependencies](release/notices/)
retain their own terms.

## Writing a music rule

```python
import muse

@muse.music_rule
def melody(previous):
    note = choose((60, 62, 64, 67))
    assert note != previous
    return note, note  # next musical state, event to play

model = muse.compose(melody, 60)
performance = model.perform(seed=47)
print([next(performance) for _ in range(16)])
```

`choose(...)` is part of the rule language: define rules in a Python source
file, write each choice as a top-level assignment, and use assertions to
reject choices that violate the music rule. Rules cannot capture local
variables from an enclosing function; pass such values as arguments instead.
`compose` builds a continuous music model; `perform` starts a reproducible
event stream. Events may be notes, chord IDs, or other musical decisions.

A performance can require a state at a future event with
`performance.require(steps_ahead, predicate)`, or several at once with
`performance.require_all(...)`. The predicates examine musical **state**,
which can include history as well as the latest note. `model.export_c(name)`
produces a small C99 event generator. C export accepts integer events from
0–127 and up to 65,535 transitions. It does not currently export scheduled
future requirements; its random sequence also differs from Python's.

## Writing a generator score

Each Cardputer arrangement has its own Python score in `generators/`. For
example, [Dark drive](generators/goth/dark_drive.py) contains:

```python
from muse.arrangement import generator
from muse.constraints import at, avoid, chord, maximum_leap, require, resolve_to

score = generator(
    name="Dark drive",
    approach="motif",
    # Eight eighth-note steps, left to right: x = play, . = rest.
    lead="xx.xx.xx",
    bass="xx.xx.xx",
    chord_every=1,  # bars per chord
    harmony=(
        avoid("repeated chords"),
        at(5, chord(2)),
        at(8, chord(4)),
    ),
    melody=(
        maximum_leap(7),
        require("no repeated notes"),
        at(4, resolve_to("third")),
        at(8, resolve_to("root")),
    ),
    shape=1,        # motif offset or arpeggio pattern (0–3)
    bass_part="driving",
    center=7,       # position in the chosen scale
)
```

This is a small embedded score language: each rhythm has eight eighth-note
steps, with `x` for a note and `.` for a rest. Choose `melody` for a moving
line, `motif` for a repeating, evolving phrase, or `arpeggio` for a chord
sequence. `chord_every` sets how many bars each chord lasts; `shape` (0–3)
chooses the motif's starting offset or one of four arpeggio patterns. It has
no effect on a melody. `bass_part` is `root`, `driving`, or `chord tones`;
`center` (0–17) is a starting scale position for melody and motif. The
shared section rules may thin the lead rhythm as the music plays.

Scores can also offer a [Euclidean rhythm](https://en.wikipedia.org/wiki/Euclidean_rhythm),
which spreads a chosen number of notes as evenly as possible through a cycle:

```python
from muse.arrangement import euclidean, generator

# Inside generator(...):
bass_variation=euclidean(3),  # 3 notes over 8 steps: x..x..x.
lead_variation=euclidean(5, rotate=1),  # rotate one step to the right
```

Each part independently chooses its normal rhythm or its variation from the
seed and keeps that choice for the performance. Some Berlin school, goth,
space rock and trance scores use this. The current engine plays eight-step
cycles; `euclidean` can describe other lengths, but arrangement rhythms must
still be eight steps. The lead may be thinned by the section rules. The
patterns are calculated at build time and stored as tiny masks in C.

### Writing musical constraints

Start with [Far beacon](generators/film/far_beacon.py). Change one rule
and render the same seed to hear what it does. Keep the comma after a
single instruction inside parentheses.

| Instruction | What the player does |
| --- | --- |
| `at(4, resolve_to("third"))` | Land on the current chord’s third on the final lead attack of bar four. Root and fifth are also available. |
| `at(5, chord(2))` | Visit palette slot 2 at the start of bar five. |
| `maximum_leap(5)` | Allow at most five semitones between attacks within a bar. Choose 5–12. |
| `require("no repeated notes")` | Forbid consecutive equal pitches within each bar. |
| `require("no repeated chords")` | Change chord at each scheduled change, including the return home. |
| `prefer("stepwise motion")` | Give moves of one or two semitones three times their usual weight. |
| `avoid("repeated notes")` | Permit repeats with one third the ordinary weight. |
| `prefer("descending fifths")` | Favour root movement down a fifth or up a fourth. |
| `avoid("repeated chords")` | Reduce the weight of staying on the same chord. |

Import the functions you use from `muse.constraints`. Both `prefer` and
`avoid` work on all four soft choices above. These factors affect path
weights, so the final frequencies depend on other rules and the melody.
The compiler rejects conflicting instructions and unreachable chord goals.

Bars count from one. Chord slots start at zero for home. In C major the
slots are C, Am, F, G and Em. In A natural minor they are Am, G, Dm, Em
and C. Schedule chord goals only on changes after bar one. The current
scores return home every eight bars. Other chord durations than one or two
bars use eight changes per phrase. The player looks ahead to the next goal
and weights legal paths by their probability of arriving on time.

Without movement rules, only bars with note goals use melodic lookahead.
Movement instructions activate it in every bar. The player works backwards
through actual attacks, keeping strong beats and arpeggios on chord tones.
By default it excludes repeats and limits leaps to seven semitones within
planned bars. The first attack may leap or repeat across a bar line.
If thinning removes all attacks in a destination bar, Muse restores the
first written one. The planner reuses 576 bytes of path weights.

The older `require_note` and `require_chord` dictionaries remain available.
Use one notation per destination type. With no note destinations Muse
defaults to a root in bar eight. Use `require_note={}` to disable that goal.

Try editing a score, then run `python3 experiments/compact_c/build.py`.
The build imports the scripts in [the catalog](generators/registry.py) and
checks the rules. Each script also defines a performance with tempo, modes,
voices, playing style and effects. Optional Python functions write contours
and entry rhythms into compact tables. The device runs the shared C planner
and audio code. See [Writing music for Muse](generators/README.md) for a
complete performance example and instructions for adding a genre.

To audition the compact C arrangement locally (using the same goth demo
instruments for every genre, without the Cardputer effects), select a genre
and score by their zero-based positions in the registry:

```sh
python3 experiments/compact_c/build.py
experiments/compact_c/build/compact_music /tmp/dark-drive.wav 16 47 1 0
```

These arguments are output file, bars, seed, genre, and generator. Omitting
the last argument lets the seed select a generator. The separate Python WAV
previews below do not use these Cardputer scores.

## Listen locally

From this directory on a Mac with Python 3 and clang:

```sh
python3 examples/synthwave/generate.py --seed 83 -o /tmp/muse-synthwave.wav
python3 examples/goth/generate.py --seed 83 -o /tmp/muse-goth.wav
python3 examples/genres/generate.py darksynth --seed 47 -o /tmp/muse-darksynth.wav
python3 -m examples.canon.canon --notes 32 --seed 47
```

The synthwave, goth, and genre previews use the shared Python mixer and
Moodler instruments compiled to C. The matching JSON records their generated
events. The canon has its own lightweight Python renderer. These previews
are separate from the continuously running C Cardputer engine.

## Cardputer ADV

The current music box runs composition and instrument synthesis in C. Build
the generated music tables and instrument patches before building the app:

```sh
python3 experiments/compact_c/build.py
python3 experiments/cardputer_adv/prepare_instruments.py
pio run -d experiments/cardputer_adv
```

See `experiments/cardputer_adv/README.md` for controls, instrument pools,
effects, memory use, and upload notes. The C engine uses compact models and
three genre-specific arrangement approaches, rather than the Python previews.

## Checks

```sh
python3 -m unittest discover -s . -p 'test_*.py' -v
```

The Python checks cover Muse rules and future requirements, canons, local
previews, and generated C sequences. Run the portable C engine, effects,
drums, tempo, and instrument checks with `python3 tools/check_c.py`.
