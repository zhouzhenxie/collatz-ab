"""Run independent coefficient-2 shards with atomic completion records."""

import argparse
from hashlib import file_digest
from pathlib import Path
import re
import subprocess
from tempfile import NamedTemporaryFile
from time import monotonic


SHARDS = 128
COVER_HASH = "ed132c88b49256664298ae879c692ff8c6c0b2e9d2a911ad1e042e4fb8e7d640"
ROOT = Path(__file__).resolve().parent
ROW = re.compile(
    r"h=7 last=2 shard=(\d+)/128 edges=(\d+) nodes=(\d+) refined=(\d+) "
    r"terminal=(\d+) audits=(\d+) hits=(\d+)"
)


def check(text, shard):
    match = ROW.fullmatch(text)
    if not match:
        raise ValueError(f"unexpected verifier transcript for shard {shard}: {text!r}")
    fields = tuple(map(int, match.groups()))
    if fields[0] != shard or fields[-1]:
        raise ValueError(f"wrong partition number or nonempty survivor set: {text!r}")
    edges, nodes, refined, terminal, audits, _ = fields[1:]
    if nodes < 1 + len(range(shard, edges, SHARDS)):
        raise ValueError(f"too few visited nodes for the assigned root edges: {text!r}")
    if max(refined, terminal, audits) > nodes:
        raise ValueError(f"invalid traversal counts: {text!r}")
    return fields[1:]


def run_shards(binary, cover, directory, shards):
    with cover.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != COVER_HASH:
            raise ValueError("the table digest differs from the independently audited cover")
    directory.mkdir(parents=True, exist_ok=True)
    with subprocess.Popen(
        [binary, cover], cwd=ROOT, text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE
    ) as process:
        assert process.stdin is not None
        assert process.stdout is not None
        try:
            for shard in shards:
                target = directory / f"shard_{shard:03d}.txt"
                if target.exists():
                    check(target.read_text().splitlines()[0], shard)
                    continue
                start = monotonic()
                process.stdin.write(f"2 {shard} {SHARDS}\n")
                process.stdin.flush()
                line = process.stdout.readline().rstrip("\n")
                check(line, shard)
                elapsed = f"wall_seconds={monotonic()-start:.3f}"
                with NamedTemporaryFile(
                    mode="w", dir=directory, prefix=f".{shard:03d}-", delete=False
                ) as temporary:
                    temporary.write(f"{line}\n{elapsed}\n")
                Path(temporary.name).replace(target)
                print(line, elapsed, flush=True)
        finally:
            process.stdin.close()
        if process.wait() != 0:
            raise subprocess.CalledProcessError(process.returncode, process.args)


def summarize(directory):
    rows = [
        check((directory / f"shard_{i:03d}.txt").read_text().splitlines()[0], i)
        for i in range(SHARDS)
    ]
    root_edges = {row[0] for row in rows}
    if len(root_edges) != 1:
        raise ValueError("shards disagree on their common first-edge count")
    print(f"shards={SHARDS} first_edges={root_edges.pop()}")
    for label, column in zip(
        ("nodes", "refined", "terminal", "audits", "hits"),
        zip(*(row[1:] for row in rows)),
    ):
        print(f"{label}={sum(column)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shard", type=int, action="append")
    parser.add_argument("--first", type=int, default=0)
    parser.add_argument("--last", type=int, default=SHARDS - 1)
    parser.add_argument("--binary", type=Path, default=ROOT / "fixed_intervals")
    parser.add_argument("--cover", type=Path, default=ROOT / "validated.bin")
    parser.add_argument("--directory", type=Path, default=ROOT / "checkpoints")
    parser.add_argument("--summary", action="store_true")
    args = parser.parse_args()
    if args.summary:
        summarize(args.directory)
        return
    shards = args.shard if args.shard is not None else range(args.first, args.last + 1)
    if not shards or any(not 0 <= shard < SHARDS for shard in shards):
        parser.error("requested shard numbers must lie in 0..127")
    run_shards(args.binary.resolve(), args.cover.resolve(), args.directory.resolve(), shards)


if __name__ == "__main__":
    main()
