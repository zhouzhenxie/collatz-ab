"""Build the fixed-point verifier and check every coefficient budget."""

import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sysconfig
from tempfile import TemporaryDirectory

from exact_helpers import MINIMUM_17


def minimum17():
    blocks = [(81,65,64,15), (243,211,128,95)]
    best = None
    words = 0

    def extend(depth, first, period, endpoint, stride):
        nonlocal best, words
        if depth==17:
            words += 1
            if best is None or first<best:
                best=first
            return
        for p,b,d,residue in blocks:
            lift=(residue-endpoint)*pow(stride,-1,d)%d
            current=endpoint+stride*lift
            z,rem=divmod(p*current+b,d)
            if rem:
                raise ArithmeticError("invalid lifted block")
            extend(depth+1,first+period*lift,period*d,z,stride*p)

    extend(0,0,1,0,1)
    if words!=2**17 or best!=MINIMUM_17:
        raise ArithmeticError("minimum-start check failed")
    print(f"minimum17={best} words={words}",flush=True)


def main():
    here=Path(__file__).resolve().parent
    minimum17()
    config=shutil.which("python3-config")
    if not config:
        raise SystemExit("python3-config with embedding support is required")
    link_flags=shlex.split(subprocess.check_output([config,"--embed","--ldflags"],text=True))
    compiler=os.environ.get("CXX","c++")
    with TemporaryDirectory(prefix="collatz-b5-") as temp:
        binary=Path(temp)/"check"
        command=[compiler,"-std=c++17","-O3","-Wall","-Wextra",
                 "-I"+sysconfig.get_path("include"),str(here/"fixed_intervals.cpp"),
                 *link_flags,"-o",str(binary)]
        subprocess.run(command,check=True)
        for order in range(2,6):
            for weight in range(1,order+1):
                subprocess.run([str(binary),str(order),str(weight)],cwd=here,check=True)


if __name__=="__main__":
    main()
