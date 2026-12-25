# Berlin School

* **Open melody** leaves space between long phrases for the tape loop to answer.
* **Evolving cell** puts a five-attack accent on the lead and a seven-attack
  accent on the bass. Each voice advances at its own pace.
* **Step sequence** trades busy and sparse patterns between two voices each bar.

## Moving accents

Try this in a Moodler patch, or change the lengths in `amber.mood` and
`divider.mood` to hear how the two parts line up.

```python
accent = accent_cycle(trigger=gate, length=5, offset=0)
wave = pulse(freq=pitch, width=0.32)
env = adsr(gate=gate, attack=0.004, decay=0.094, sustain=0.14, release=0.059)
output(wave * env * (0.35 + 0.25 * accent))
```

The first, sixth and eleventh attacks are louder. Set offset to 2 to start
on the third attack instead. Length is clamped to 1–64 and offset to 0
through length minus one. Each instance starts at zero on initialization.
Only a transition from zero or negative to positive advances the count.
The result stays at 0 or 1 until the next attack, across rests, ties and bar lines.
