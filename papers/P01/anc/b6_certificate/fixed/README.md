# Independent order-six verification

The single-core integer search completed all 133 partitions. It visited
14,525,575,592 nodes, refined 38,461,546 intermediate states, and tested
26,083,787 terminal rational slopes with exact integers. None met the
necessary condition for a six-summand collision of span at least 17.
A further 13,830 periodically sampled search intervals contained their
independently reconstructed exact rational values. The short-span and
lower-order results cited in the main proof cover the other cases.

## Reproduction

Use a little-endian Linux system with Python 3.11 or newer, matching
Python development headers, `python3-config --embed`, and a C++17 compiler
supporting unsigned 128-bit integer arithmetic. From this directory:

```sh
sha256sum -c FIXED_SHA256SUMS
python3 -B check_summary.py counts.txt
python3 -B reproduce.py
```

The first two commands check the archived files and completeness of the
partition list. The third recomputes the minimum positive 17-block start,
rebuilds the cover and both audit and search executables in a temporary
directory, verifies the cover digest, runs every partition, and compares
the complete transcript byte for byte. The accompanying `jobs.txt` uses
one whole search each for latest coefficients 2 through 6, followed by
all 128 first-edge residues for latest coefficient 1. The corresponding
numbers of possible first edges for coefficients 1 through 6 are
97, 37, 14, 5, 0, 0. Empty root-edge partitions are retained.

For a shorter build-and-replay check, `python3 -B reproduce.py --smoke`
reconstructs and audits all 38 covers and reruns the complete latest-weight
2 partition and latest-weight 1 shard 54. The latter includes an exact
terminal comparison and over 100 million search nodes.

The archived search process used 941.52 seconds of user CPU, 0.13 seconds
of system CPU and 941.88 seconds elapsed, with 228,348 KiB peak resident
memory and exit status zero. These figures exclude compilation and
initial production of the verified cover. Full reproduction temporarily
writes approximately 162 MiB of verified cover data.

## Cover certification

The primary implementation supplies candidate coarse and fine tables.
`export.cpp` exports their intervals, checks that its coarse lookup
bitmap contains every needed padded grid point and checks the fine
lookup index against the intervals. The independent `audit.cpp` consumes
only the exported interval lists. It checks every stated scale and
budget, positivity of sizes, sorted disjointness, membership of zero and
all self- and child-cover inclusions for both inverse factors. Exact
integer comparisons establish that each complete image interval is
contained in one destination interval. The audit covers 38 tables with
10,611,696 intervals, 340 invariance conditions and 28,801,624 interval
images. The search reads the certified table bytes with SHA-256
`ed132c88b49256664298ae879c692ff8c6c0b2e9d2a911ad1e042e4fb8e7d640`.

## Integer search

For a suffix with current signed slope y, prepending a nonzero coefficient
c across l blocks of which b are B gives
`c + y * 3^(4l+b) / 2^(6l+b)`. Clearing powers of two proves every partial
slope is nonzero: the latest nonzero coefficient has magnitude at most six,
whereas every earlier term carries at least six additional powers of two.
For the remaining positive and negative masses p,n the permitted interval
is bounded by −p·64/81 and n·64/81 with the exact tolerance 24/m17 on
either side. The calculation rounds these bounds outwards by a standard
grid unit of 2^−48, greater than the tolerance. The certified earlier-sum
covers additionally exclude a suffix only when its negated interval,
expanded outwards by a whole cover-grid unit, misses the relevant cover.
The fixed verifier builds its own lookup indices and uses integer
queries throughout.

The exact rational gaps of lengths through 512 have disjoint enclosing
dyadic intervals. At every relevant node, an explicit check shows that
even the smallest omitted gap is too large. Products of unsigned
128-bit integers implement interval comparisons; floor and ceiling use
integer shifts and remainders. Wide or sign-uncertain states are
reconstructed exactly and enclosed at a locally adapted dyadic scale.
Every terminal interval surviving the screen is compared to 24/m17 by
exact integer cross multiplication. The necessary slope inequality
follows by inverting the suffix translations, which lie between −4 and
0, and using the independently recomputed minimum
m17=22265218824390426280160580303 for spans at least 17.
