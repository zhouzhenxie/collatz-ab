"""Rebuild the three B7 verifiers and compare complete or sample transcripts."""

import argparse
from hashlib import file_digest
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import sysconfig
from tempfile import TemporaryDirectory

from verify_records import FIXED_C2, FIXED_HIGH, PRIMARY, ROOT, check_manifest, verify_records


B6_FIXED = ROOT.parent / "b6_certificate" / "fixed"
COVER_HASH = "ed132c88b49256664298ae879c692ff8c6c0b2e9d2a911ad1e042e4fb8e7d640"
PRIMARY_FILES = ("b7_batch.cpp", "reachable.hpp", "fine_reachable.hpp", "run_partial.py")
C2_FILES = ("fixed_intervals.cpp", "checked_cover.hpp", "exact_helpers.py", "run.py")
HIGH_FILES = ("fixed_intervals.cpp", "exact_helpers.py", "jobs.txt")


def copy_sources(source, target, names):
    target.mkdir()
    for name in names:
        shutil.copyfile(source / name, target / name)


def build(cxx, source, binary, *, embedding=(), flags=()):
    subprocess.run(
        [*cxx, "-O3", "-std=c++17", "-UNDEBUG", "-Wall", "-Wextra", *flags,
         source, *embedding, "-o", binary],
        check=True,
    )


def build_cover(cxx, scratch):
    for name in ("export", "audit"):
        build(cxx, B6_FIXED / (name + ".cpp"), scratch / name)
    cover = scratch / "validated.bin"
    with subprocess.Popen([scratch / "export", "--export"], stdout=subprocess.PIPE) as source:
        try:
            receipt = subprocess.check_output([scratch / "audit", cover], stdin=source.stdout)
        finally:
            source.stdout.close()
        if source.wait():
            raise ValueError("the B6 cover exporter did not finish")
    if receipt != (B6_FIXED / "receipt.txt").read_bytes():
        raise ValueError("the certified cover receipt differs")
    with cover.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != COVER_HASH:
            raise ValueError("the verified cover digest differs")
    print(receipt.decode().strip(), flush=True)
    return cover


def compare_checkpoint(expected, actual, clock_prefix):
    def records(path):
        return [line for line in path.read_bytes().splitlines() if not line.startswith(clock_prefix)]

    if records(expected) != records(actual):
        raise ValueError(f"deterministic checkpoint differs for {expected.name}")


def replay_primary(cxx, embedding, scratch, smoke, workers):
    target = scratch / "primary"
    copy_sources(PRIMARY, target, PRIMARY_FILES)
    binary = target / "b7_batch"
    build(cxx, target / "b7_batch.cpp", binary, embedding=embedding,
          flags=("-fno-fast-math", "-ffp-contract=off"))
    if smoke:
        samples = (("3", "0", "1"), ("2", "127", "128"))
        for last, shard, total in samples:
            expected = PRIMARY / "checkpoints" / f"c{last}_{int(shard):03d}of{total}.done"
            actual = subprocess.check_output([binary, last, shard, total, "7"], cwd=target)
            if actual.splitlines() != expected.read_bytes().splitlines()[:-1]:
                raise ValueError(f"primary sample differs for {expected.name}")
        print("Primary sample, two partitions match.", flush=True)
        return
    subprocess.run([sys.executable, "-B", "run_partial.py", str(workers)], cwd=target, check=True)
    for expected in sorted((PRIMARY / "checkpoints").glob("*.done")):
        compare_checkpoint(expected, target / "checkpoints" / expected.name, b"wall_seconds ")
    print("Primary traversal, all 133 partitions match.", flush=True)


def replay_fixed_c2(cxx, embedding, scratch, cover, smoke):
    target = scratch / "fixed_c2"
    copy_sources(FIXED_C2, target, C2_FILES)
    build(cxx, target / "fixed_intervals.cpp", target / "fixed_intervals", embedding=embedding)
    command = [sys.executable, "-B", "run.py", "--cover", cover]
    if smoke:
        command += ["--shard", "32", "--shard", "127"]
        shards = (32, 127)
    else:
        shards = range(128)
    subprocess.check_output(command, cwd=target)
    for shard in shards:
        name = f"shard_{shard:03d}.txt"
        compare_checkpoint(FIXED_C2 / "checkpoints" / name, target / "checkpoints" / name,
                           b"wall_seconds=")
    print(f"Independent coefficient 2, {len(shards)} partitions match.", flush=True)


def replay_fixed_high(cxx, embedding, scratch):
    target = scratch / "fixed_c3_to_7"
    copy_sources(FIXED_HIGH, target, HIGH_FILES)
    binary = target / "fixed_intervals"
    build(cxx, target / "fixed_intervals.cpp", binary, embedding=embedding)
    result = subprocess.check_output(
        [binary, "no-cover"], input=(target / "jobs.txt").read_bytes(), cwd=target
    )
    if result != (FIXED_HIGH / "counts.txt").read_bytes():
        raise ValueError("independent coefficients 3–7 transcript differs")
    print("Independent coefficients 3–7, all five roots match.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true",
                        help="replay representative partitions and all high fixed-point roots")
    parser.add_argument("--workers", type=int, choices=range(1, 5), default=1,
                        help="worker count for full primary replay")
    args = parser.parse_args()
    os.environ.pop("PYTHONOPTIMIZE", None)
    check_manifest()
    verify_records()
    cxx = shlex.split(os.environ.get("CXX", "c++"))
    if not cxx:
        raise ValueError("CXX selects no compiler")
    python_config = shutil.which("python3-config")
    if not python_config:
        raise RuntimeError("matching python3-config with embedding support is required")
    ldflags = shlex.split(
        subprocess.check_output([python_config, "--embed", "--ldflags"], text=True)
    )
    embedding = ("-I" + sysconfig.get_path("include"), *ldflags)
    with TemporaryDirectory(prefix="collatz-b7-") as folder:
        scratch = Path(folder)
        cover = build_cover(cxx, scratch)
        replay_primary(cxx, embedding, scratch, args.smoke, args.workers)
        replay_fixed_c2(cxx, embedding, scratch, cover, args.smoke)
        replay_fixed_high(cxx, embedding, scratch)


if __name__ == "__main__":
    main()
