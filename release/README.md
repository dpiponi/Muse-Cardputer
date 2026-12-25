# Muse Music Box · Cardputer ADV

![Muse player and controls, layout preview](screens.svg)

Muse starts playing through the built-in speaker after boot. Use **1** to lower
the volume. Try **P** and **N** to explore the genres. Found a generator you
like? Press **S** to keep it and roll another seed. **G** keeps the seed and
switches generators. **R** selects a fresh seed and lets Muse pick a generator
within this genre. The same generator can come up again.

**E** toggles the selected effects or noise layer when available. **3** and
**4** adjust bass in 10% steps. **H** opens or closes help. **T** shows a
snapshot of average and peak render load. Press it again to go back.
Playback continues while you read. Settings last until restart.

## Installing

This build targets the M5Stack Cardputer ADV with 8 MB flash. Save anything
you want to keep first. Installing replaces the bootloader, partition table
and running application and can erase settings. Use a USB data cable.

* In M5Burner choose the Cardputer ADV device and the Muse release.
  Check the port and use Burn. Disconnect other boards if unsure.
* For a local image use the combined `.bin` at offset **0x0**. With esptool 5
  installed, in the unpacked release directory substitute your actual port.

```sh
shasum -a 256 -c SHA256SUMS
python3 -m esptool --chip esp32s3 --port PORT write-flash 0x0 Muse-Cardputer-ADV-*.bin
```

Use only one combined image. If the board remains in download mode after
verification, tap reset without holding G0.

## Rebuild from source

Install Python 3.10+, make, a C and C++ compiler and PlatformIO Core.
The first build needs internet access for dependencies. Use the project root.

```sh
make release
```

The target regenerates Moodler and Muse tables, runs the Python and C tests,
builds the standard Cardputer environment and verifies the combined image.
The package is in `build/release`. The Mac-only additional check is
`make check-macos`. See the project's `experiments/cardputer_adv/platformio.ini`
for exact direct dependencies. The release uses the normal player, with
the benchmark disabled. Change the version in `src/screen.h` under
`experiments/cardputer_adv` and in the listing together.

## Credits

Muse by Dan Piponi. Original Muse code is under MIT. Moodler retains its
BSD 2-Clause notice. See LICENSE, MOODLER-LICENSE.txt and the notices
directory in the release. The cover was created with OpenAI image generation.
