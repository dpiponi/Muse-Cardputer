# Dub

* [Version Pressure](version_pressure.py) sends a kick and rim, then an isolated rim, into the delay. A [short spring model](tank.mood) follows it. The bass keeps playing as the other parts drop away.
* [Digital Yard](digital_yard.py) cuts the keyboard for two bars after the feedback rises. The machine beat and bass keep moving underneath.
* [Orbital Drift](orbital_drift.py) records the upper voice into a long loop. Chimes return over a different chord, sometimes with no bass or drums underneath.

Run `python3 tools/song.py generators/dub/orbital_drift.py --bars 32 --seed 1 2` from the project root.

## Play the delay from a score

```python
effects=Effects(
    route="drums", echo=1, echo_mix=.69,
    throws="....x..." "..x.....",
    ride=(.45, .68, .93, .31),
    damping=.68,
)
```

Each character in throws is one eighth note. Use 8, 16 or 32 steps. An x feeds that window into the delay. A dot closes the input and leaves the dry sound and old repeats playing. All sounds on the selected route at that instant go in together. Isolate an individual drum by leaving space around its hit. Omit throws for a continuous send.

Each ride value is a feedback target at the start of a bar. The player glides to the next target and wraps around. Use 2–16 values between zero and .98. A ride overrides the seeded feedback range. Higher damping removes more treble on each circulation.

Use `loop_seconds=(5.5, 13.5)` for a free-running 4-bit tape echo instead of tempo sync. Equal endpoints fix the length. This reuses the ordinary echo buffer for up to 24 seconds. The live path stays at 48 kHz. Use either dotted timing or loop_seconds. Tape Garden's separate tape preset still handles its own swells and drone.

The [spring module](../../moodler/modules/spring.msl) is a short feedback line with twelve all-pass stages. It returns the wet signal alone. In tank.mood the patch removes bass from the spring input and mixes its return with the dry sound.
