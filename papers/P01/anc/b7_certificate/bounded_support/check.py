"""Replay both exact bounded-support checks."""

from pathlib import Path
from subprocess import check_output
import sys


ROOT = Path(__file__).resolve().parent

for script, flag in (("integer_sieve", "--support"),
                     ("coefficient_words", "--maximum")):
    actual = check_output([sys.executable, "-B", script + ".py", flag, "6"], cwd=ROOT)
    if actual != (ROOT / (script + ".txt")).read_bytes():
        raise ValueError(f"{script} does not reproduce the recorded output")
    print(actual.decode().rstrip())
