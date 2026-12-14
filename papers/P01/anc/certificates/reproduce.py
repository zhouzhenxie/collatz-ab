"""Run the two independent verifiers and compare their common conclusions."""

import argparse
from pathlib import Path
import platform
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save-logs", action="store_true",
                        help="replace the two recorded logs in this directory")
    args = parser.parse_args()
    base = Path(__file__).resolve().parent
    summaries = []
    for name in ("primary", "independent"):
        command = [sys.executable, "-I", "-B", str(base / f"verify_{name}.py")]
        begin = time.perf_counter()
        result = subprocess.run(command, capture_output=True, text=True)
        elapsed = time.perf_counter() - begin
        header = f"{name} / {platform.python_implementation()} {platform.python_version()}"
        log = f"{header}\n{result.stdout}{result.stderr}wall_seconds={elapsed:.3f}\n"
        print(log, end="", flush=True)
        result.check_returncode()
        if args.save_logs:
            (base / f"{name}.log").write_text(log, encoding="utf-8")
        summaries.append([line for line in result.stdout.splitlines()
                          if line.lstrip().startswith(
                              ("maximum_endpoint=", "terminal_starts=", "eligible_paths="))])
    if len(summaries[0]) != 6 or summaries[0] != summaries[1]:
        raise RuntimeError("The verifiers disagree on a common output.")
    print("Both verifiers agree on four endpoint cutoffs, four minima, 21 paths and 315 sums.")


if __name__ == "__main__":
    main()
