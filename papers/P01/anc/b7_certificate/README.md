# A restriction on seven-term equalities

On a positive integer A/B path, suppose two distinct multisets of seven
boundary values have the same sum. After common terms are cancelled, the
largest participating value occurs exactly once on its side of the equality.
The two searches documented here exhaust the cases in which its multiplicity
is 2 through 7. At multiplicity one, supports of size nine through fourteen remain open. The separate support directory at the top level of the supplement excludes sizes up to eight.
The bounded_support subdirectory excludes collisions involving at most
six distinct boundary values in that remaining case. It contains two
separate exact searches and a transcript checker.

## Check the archived records

Run from this directory using Python 3.11 or later.

```sh
python3 -B verify_records.py
```

The checker verifies file hashes, completeness of the partition lists and
the reported counts. It also enumerates the 55 first edges of the independent
coefficient-two search with exact fractions. It reads the completed records
without rerunning the exhaustive traversals.
Use the command below to rerun both bounded-support searches.

    python3 -B bounded_support/check.py

| Traversal | Latest coefficient | Completed partitions | Visited nodes | Exact refinements | Exact terminal tests | Survivors |
|---|---:|---:|---:|---:|---:|---:|
| Primary | 2–7 | 133 | 9,092,748,242 | 127,792,930 | | 0 |
| Independent fixed point | 2 | 128 | 7,556,319,482 | 10,612,547 | 8,449,519 | 0 |
| Independent fixed point | 3–7 | 5 | 139,298,996 | 213 | 313 | 0 |

The primary refinement counter includes its exact terminal comparisons.
The independent coefficient-two traversal recorded 7,194 exact spot checks of
enclosures. Empty first-edge partitions are included in the records.

## Replay the calculations

Use a little-endian Linux system with a C++17 compiler supporting 128-bit
unsigned integers, Python 3.11 or later, and a matching `python3-config`
with embedding support. Keep `b6_certificate` beside `b7_certificate`
in the publication archive.

```sh
python3 -B replay.py --smoke
python3 -B replay.py
```

The first command builds all three verifiers, rebuilds and independently
audits the order-six enclosure tables, and replays two primary partitions,
two independent coefficient-two partitions and all five independent roots
for coefficients 3 through 7. The second repeats all 266 partitions across
the three traversals and checks every deterministic transcript. Wall-clock
timings are excluded from comparisons. The full primary traversal can use
`--workers 2` through `--workers 4` when appropriate. The independent
traversal uses one worker. Each run uses a temporary directory and leaves
the archived records untouched. The verified cover takes approximately
162 MiB of temporary disk space. It is reconstructed from the B6 source
with its independently checked interval containments and SHA-256, and is
therefore omitted as a binary artifact.

## Arithmetic covered by the certificate

The order-six theorem rules out a collision whose two masses after
cancellation are below seven. The short-span certificate covers the case
of at most sixteen blocks. For the remaining cases let `R_i` be the
forward slope from the first participating boundary to the i-th one.
Inverting the affine maps bounds each nonnegative translation error by
65/17. With seven terms on each side, this gives the slope test

    abs(sum_i c_i R_i) < 28/m17 < 2^(-89)
    m17 = 22265218824390426280160580303

The order-six certificate independently checks this minimum admissible
seventeen-block start.

The primary traversal uses outward-rounded binary64 search intervals
and arbitrary-precision exact refinement. The independent fixed-point
traversals use outward-rounded integer intervals and independently
constructed exact gap mantissae. The coefficient-two traversal shares
only the enclosure tables previously validated by separate integer
arithmetic. The table inequalities depend on the remaining signed
masses, so they apply at order seven whenever the required table is
present. Both independent searches use exact terminal comparisons at
tolerance 28/m17.
`fixed_c3_to_7` uses no enclosure tables. The two programs can enumerate
different numbers of conservative first edges without any loss of
coverage.
