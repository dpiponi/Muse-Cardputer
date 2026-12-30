"""Choir Ah feeds the same overlapping loops as Tape Garden."""
from dataclasses import replace
from generators.ambient import tape_garden as original
from generators.sacred import CHOIR

entries = original.entries
score = replace(original.score, name="Cloister")
performance = replace(original.performance,
                      voices=(CHOIR, original.performance.voices[1]),
                      gains=(0, original.performance.gains[1]))
