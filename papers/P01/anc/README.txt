Sharp additive uniqueness on expanding affine paths and two Collatz parity blocks
Computational supplement | Zhouzhen Xie | 13 December 2026

Begin here. Run commands in the directory containing this file. Paper
compilation uses only the TeX sources. The main analytic results, including
the critical exchange and the minimum for a prescribed nonzero constant
difference, do not require a search. Programs in this supplement supply the
finite checks, including the large searches in the appendices.

Environment
-----------
Use little-endian Linux, Python 3.11 or later (tested with CPython 3.12.3),
g++ with C++17, __int128 and IEEE binary64, matching Python development
headers and python3-config --embed, bash, sh, GNU time, diff, cmp and
sha256sum. Keep assertions enabled. Do not enable fast-math. Allow a few
GiB of temporary storage and RAM. Replays use temporary copies and create
no binaries in the supplied source tree.

Replay levels
-------------
    python3 -B verify.py records
    python3 -B verify.py short
    python3 -B verify.py smoke
    python3 -B verify.py full --workers 4

Each command is self-contained. The default (records) checks component
manifests, exact first edges at order six and the archived six- and
seven-term records. It does not repeat the searches. Short adds exact
analytic regression tests, a two-ended modular decoder, the 17-block
minimum and both complete eight-boundary grid searches with their Python
inclusion audit. Smoke also rebuilds the older cover, audits all cover
inclusions, and checks selected long-span partitions. Full includes short,
both four-term searches, the short-span and three-point searches, both
five-term searches, *all* primary and fixed-point partitions at order six,
all seven-term partitions with last coefficient at least two, and the
legacy support-at-most-six test. Full can take hours. Use --workers 1
through 4 for the parallel primary searches. Large partitions are uneven.
The fixed-point replays are serial. Wall times need not reproduce.

Record layout
-------------
records.json stores 433 text files as relative path to text mappings.
This avoids submission of hundreds of separate checkpoints and avoids
using .log filenames as uploaded artifacts. All program sources are plain
files. The top-level driver expands the records before running programs.
To use the individual component instructions, first run

    python3 -B verify.py unpack --destination ../expanded

Use a new directory outside the supplement. In the expanded copy run the
commands in the individual README files. The helper verify_release.py
alone does NOT replay every large primary partition. Use the full command
above for this. Component manifests include timing files as archival data.

Map to the article
------------------
Sections 2-5     affine_templates, critical_orders, support/check.py
Appendix A       certificates
Appendix B       short_span_certificate, both_ends.cpp and check_both.py
Appendix C       b5_certificate
Appendix D       b6_certificate, b6_certificate/fixed, three_point_certificate
Appendix E.1     b7_certificate, including the fixed-point branches
Appendix E.2     support/run_add.sh, audit_support.py and verify_runs.py

The two Appendix E.2 searches share the grid builder. The separate
integer inclusion audit uses its cell query interface. The old
b7_certificate/bounded_support result is superseded by the eight-value
argument. Seven-term equalities on 9 to 14 distinct surviving values with
the latest value used once remain unresolved. No test asserts an infinite
positive path. See the paper for the use of AI in development and review.
