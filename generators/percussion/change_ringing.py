"""Six bells ring distinct rows and return to rounds by adjacent swaps."""
from muse.performance import Effects, Performance
from muse.arrangement import PermutationRows, generator

score = generator(
    name="Change Ringing",
    approach="motif",
    lead="xxxxxxxx",
    bass="........",
    chord_every=2,
    require_note={},
    shape=0,
    bass_part="root",
    center=10,
)


permutation_rows = PermutationRows(
    notes=(77, 76, 74, 72, 71, 69),
    # Place 1 swaps the first two bells. Several pairs can swap together.
    changes=((1, 3, 5), (2, 4), (1,), (2,), (3,), (4,), (5,),
             (1, 4), (2, 5), (1, 5)),
    rows=16,
    gap=1,
)


performance = Performance(
    tempo=(72, 96),
    modes=("major",) * 3,
    voices=("../../examples/starter/fm_bell.mood", "tower_bell.mood"),
    gains=(.48, .42),
    effects=Effects(route="master", reverb=1, reverb_mix=.56),
)
