"""Octave Canon with independent vocal patches on both parts."""
from dataclasses import replace
from generators.baroque import counter_melody as original

voice_leading = original.voice_leading
counterpoint = original.counterpoint
score = replace(original.score, name="Cathedral")
performance = replace(original.performance, voices=("alto.mood", "tenor.mood"), gains=(0, 0))
