"""Verify integrity, partition coverage, and survivor counts in the B7 archive."""

import argparse
from hashlib import file_digest
from pathlib import Path
import re
from subprocess import check_output
import sys


ROOT = Path(__file__).resolve().parent
PRIMARY = ROOT / "primary"
FIXED_C2 = ROOT / "fixed_c2"
FIXED_HIGH = ROOT / "fixed_c3_to_7"
FIXED_ROW = re.compile(
    r"h=7 last=(\d+) shard=0/1 edges=(\d+) nodes=(\d+) refined=(\d+) "
    r"terminal=(\d+) audits=(\d+) hits=(\d+)"
)
PRIMARY_SUMMARY = b"133 complete jobs {'near': 0, 'refined': 127792930, 'visited': 9092748242}\n"
C2_SUMMARY = (
    b"shards=128 first_edges=55\nnodes=7556319482\nrefined=10612547\n"
    b"terminal=8449519\naudits=7194\nhits=0\n"
)


def check_manifest():
    root = ROOT.resolve()
    listed = set()
    for row in (root / "SHA256SUMS").read_text().splitlines():
        digest, relative = row.split("  ", 1)
        path = (root / relative).resolve()
        if not path.is_relative_to(root) or path in listed:
            raise ValueError(f"invalid or repeated path in manifest: {relative}")
        listed.add(path)
        with path.open("rb") as stream:
            if file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(f"SHA-256 differs for {relative}")


def check_partition_set(directory, expected):
    seen = {path.name for path in directory.iterdir() if path.is_file()}
    if seen != expected:
        raise ValueError(f"missing or unexpected records in {directory}")


def verify_records():
    expected = {f"c2_{shard:03d}of128.done" for shard in range(128)}
    expected |= {f"c{last}_000of1.done" for last in range(3, 8)}
    check_partition_set(PRIMARY / "checkpoints", expected)
    for name in sorted(expected):
        weight = int(name[1])
        edges = {2: 56, 3: 27, 4: 11, 5: 4, 6: 0, 7: 0}[weight]
        rows = (PRIMARY / "checkpoints" / name).read_text().splitlines()
        if len(rows) != 2 or f"first={edges} " not in rows[0] or " near=0 " not in rows[0]:
            raise ValueError(f"invalid primary coverage row in {name}")
    primary = check_output(
        [sys.executable, "-B", "summarize.py", "checkpoints"], cwd=PRIMARY
    )
    if primary != PRIMARY_SUMMARY or primary != (PRIMARY / "summary.txt").read_bytes():
        raise ValueError("primary summary differs")
    print("Primary traversal:", primary.decode().strip())

    check_partition_set(
        FIXED_C2 / "checkpoints",
        {f"shard_{shard:03d}.txt" for shard in range(128)},
    )
    roots = check_output([sys.executable, "-B", "audit_roots.py"], cwd=FIXED_C2)
    if b"exact first edges=55\n" not in roots:
        raise ValueError("exact first-edge audit differs")
    c2 = check_output([sys.executable, "-B", "run.py", "--summary"], cwd=FIXED_C2)
    if c2 != C2_SUMMARY:
        raise ValueError("fixed-point coefficient-2 summary differs")
    print("Independent fixed point, coefficient 2:\n" + c2.decode().rstrip())

    rows = []
    for line in (FIXED_HIGH / "counts.txt").read_text().splitlines():
        match = FIXED_ROW.fullmatch(line)
        if not match:
            raise ValueError("malformed fixed-point coefficients 3–7 record")
        row = tuple(map(int, match.groups()))
        weight, edges, nodes, refined, terminal, audits, hits = row
        if (edges != {3: 26, 4: 10, 5: 4, 6: 0, 7: 0}.get(weight)
                or hits or nodes < 1 + edges or max(refined, terminal, audits) > nodes):
            raise ValueError("invalid fixed-point coefficients 3–7 coverage row")
        rows.append(row)
    if [row[0] for row in rows] != [7, 6, 5, 4, 3]:
        raise ValueError("incomplete fixed-point coefficients 3–7 roots")
    totals = tuple(map(sum, zip(*(row[2:] for row in rows))))
    if totals != (139298996, 213, 313, 132, 0):
        raise ValueError("fixed-point coefficients 3–7 totals differ")
    print("Independent fixed point, coefficients 3–7:",
          "5 roots; 139298996 nodes; 313 terminal tests; 0 hits.")


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    check_manifest()
    verify_records()


if __name__ == "__main__":
    main()
