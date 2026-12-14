"""Replay the certificates through order six and check the partial order-seven records."""

import argparse
from fractions import Fraction
import os
import re
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parent


def run(directory, command, baseline=None):
    cwd = ROOT / directory
    print("\n" + directory + " — " + " ".join(command), flush=True)
    if baseline is None:
        subprocess.run(command, cwd=cwd, check=True)
        return
    result = subprocess.run(command, cwd=cwd, check=True, stdout=subprocess.PIPE)
    sys.stdout.buffer.write(result.stdout)
    if result.stdout.splitlines() != (cwd / baseline).read_bytes().splitlines():
        raise RuntimeError("Transcript differs from " + baseline)


def audit_six(directory):
    """Check each six-term first branch independently of both C++ roundings."""
    eps = Fraction(1, 2**89)
    first_omitted = Fraction(81, 64)**8
    if first_omitted <= 6 + eps:
        raise ValueError("Insufficient gap bound")
    rows = (directory / "fixed" / "counts.txt").read_text().splitlines()
    if len(rows) != 133:
        raise ValueError("Incomplete set of fixed-point records")
    for c in range(1, 7):
        counts = []
        for q in (Fraction(13, 16), Fraction(64, 81)):
            total = 0
            for a in range(-6, 7-c):
                if not a:
                    continue
                p, n = 6-c-max(a, 0), 6-max(-a, 0)
                for length in range(1, 8):
                    for b in range(length+1):
                        y = a + c*Fraction(81, 64)**length*Fraction(3, 2)**b
                        total += (-p*q-eps <= y <= n*q+eps)
            counts.append(total)
        primary, fixed = counts
        partitions = 128 if c == 1 else 1
        for j in range(partitions):
            name = f"c{c}_{j:03d}of{partitions}.done"
            row = (directory / "b6_checkpoints" / name).read_text().splitlines()
            expected = rf"c={c} shard={j}/{partitions} first={primary} refined=\d+ near=0 nodes [0-9 ]+"
            if len(row) != 2 or not re.fullmatch(expected, row[0]):
                raise ValueError("Unexpected primary six-term record in " + name)
        expected = {f"h=6 last={c} shard={j}/{partitions} edges={fixed}" for j in range(partitions)}
        actual = {r.split(" nodes=")[0] for r in rows
                  if r.startswith(f"h=6 last={c} ") and r.endswith(" hits=0")}
        if expected != actual:
            raise ValueError(f"Fixed-point root coverage differs for c={c}")
    print("Both sets of six-term first-branch counts match exact enumeration.", flush=True)


def check_six_records():
    audit_six(ROOT / "b6_certificate")
    run("b6_certificate", [sys.executable, "-B", "summarize_b6.py", "b6_checkpoints"],
        "primary_summary.txt")
    run("b6_certificate/fixed", [sys.executable, "-B", "check_summary.py", "counts.txt"],
        "summary.txt")


def main():
    os.environ.pop("PYTHONOPTIMIZE", None)
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-six-records", action="store_true",
                        help="only check the six-term partition records and exact first-branch counts")
    if parser.parse_args().check_six_records:
        check_six_records()
        print("Six-term record checks passed. No full search was run.")
        return
    python = sys.executable
    run("critical_orders", [python, "-B", "check_orders.py"])
    run("critical_orders", [python, "-B", "check_cap.py"])
    run("affine_templates", [python, "-B", "check_templates.py"])
    run("certificates", [python, "-B", "reproduce.py"])
    run("short_span_certificate", ["bash", "verify.sh"])
    with TemporaryDirectory(prefix="collatz-three-points-") as scratch:
        csv = Path(scratch) / "retained.csv"
        baseline = (ROOT / "three_point_certificate" / "retained.csv").read_bytes()
        for script, arguments, transcript in (
            ("three_points.py", ["144"], "primary.txt"),
            ("audit_three_points.py", [], "independent.txt"),
        ):
            run("three_point_certificate",
                [python, "-B", script, *arguments, "--sieve-csv", str(csv)], transcript)
            if csv.read_bytes() != baseline:
                raise RuntimeError("Candidate list differs for " + script)
    run("b5_certificate", ["bash", "reproduce_primary.sh"], "primary.log")
    run("b5_certificate", [python, "-B", "run_certificate.py"], "counts.txt")
    check_six_records()
    run("b6_certificate/fixed", [python, "-B", "reproduce.py"])
    run("b7_certificate", [python, "-B", "verify_records.py"])
    run("b7_certificate/bounded_support", [python, "-B", "check.py"])
    print("\nAll selected replays and archived-record checks passed.", flush=True)


if __name__ == "__main__":
    main()
