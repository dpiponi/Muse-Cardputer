# Psychedelic Fusion

* **Glass Gecko** (116–133 BPM) uses a picked string through a resonant filter. The hit pattern on the hat repeats over seven subdivisions against the main groove. For a different guitar articulation, adjust Pickup, Drive and Sweep in liquid.mood.
* **Moon Pool** (86–104 BPM) gives the flute a rising three-bar call and a reversed reply. A clay centre stroke and Night Ferry's wooden rim mark the long and short beats. Change the lilt in moon_pool.py to straighten the rhythm.
* **Phase Probe** (138–148 BPM) syncs the bass to sixteenth notes. In its pulse strings, r plays the root, o jumps an octave and dots leave room for the kick. The filter in probe.mood drifts independently of the beat.

Run this from the project root to compare seeds with different instruments and arrangements.

```sh
python3 tools/song.py generators/psychedelic_fusion/glass_gecko.py --bars 16 --seed 1 2 3
```
