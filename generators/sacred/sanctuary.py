"""Still Water with a vocal lead and its original sustained strings."""
from dataclasses import replace
from generators.minimalism import still_water as original
from generators.sacred import CHOIR

contour = original.contour
entries = original.entries
score = replace(original.score, name="Sanctuary")
performance = replace(original.performance,
                      voices=(CHOIR, original.performance.voices[1]),
                      borrow_leads=(), borrow_basses=())
