# Reproducing the four-term-sum certificate

This directory contains two independent verifications that the boundary values of every positive integer path made of the Collatz blocks `OOOOEE` and `OOOOOEE` have unique unordered four-term sums. Four summands may include repeated indices. A terminal boundary may be even.

## Run from any working directory

Use Python 3.9 or newer. After extracting the submission, substitute the actual location of this directory in the command below. The driver locates its two sibling scripts using its own absolute path.

```sh
python3 "/absolute/path/to/extracted/certificates/reproduce.py"
```

The driver runs the two verifiers sequentially in isolated Python mode, enables their assertions, prints both transcripts and compares their common outputs. The scripts use the Python standard library. A normal run leaves the recorded logs intact. To regenerate both log files in an extracted copy, add `--save-logs`.

The final line of a successful run is

```text
Both verifiers agree on four endpoint cutoffs, four minima, 21 paths and 315 sums.
```

## What the implementations check

- `verify_primary.py` searches backward through distinct participating indices, using the remaining positive or negative coefficient mass to bound cancellation. It obtains the four path minima by lifting the starting residue classes and checks every positive start up to 79,546 in the last stage.
- `verify_independent.py` generates each ordered signed coefficient list from compositions, then bounds the remaining sum by a summation-by-parts interval. It composes all words at each required depth, including all 1,048,576 words of length 20. It reconstructs the last two-block paths from their congruences and verifies each original parity step.
- Each implementation handles all residual masses 2, 3 and 4 after cancellation of shared indices. Its tests use exact integers or rational numbers. The ranges appearing in the output follow from the proof in the appendix.
- `primary.log` and `independent.log` record the full checked outputs. The counts after `nodes_by_support` run from support size 3 through the largest feasible support. Different counts reflect the two implementations' pruning rules.

The recorded sequential run used CPython 3.12.3. Wall time was 24.858 seconds for the primary implementation and 13.121 seconds for the independent implementation, about 38 seconds combined. Timing depends on the machine and its load.
