"""Build the independent verifier, check the cover, then replay the full search."""

import hashlib
import argparse
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import sysconfig
from tempfile import TemporaryDirectory


GRID_HASH="ed132c88b49256664298ae879c692ff8c6c0b2e9d2a911ad1e042e4fb8e7d640"
MIN17=22265218824390426280160580303


def minimum_check():
    # In reverse word order, one prepended block changes the residue class
    # x=u mod m to x=(d*u-b)/p mod d*m. Odd inverses are taken once.
    inverses=[pow(p,-1,1<<119) for p in (81,243)]
    best=None
    count=0
    def visit(n,u,m):
        nonlocal best,count
        if n==17:
            if best is None or u<best:
                best=u
            count+=1
            return
        for inv,d,b in zip(inverses,(64,128),(65,211)):
            mod=d*m
            visit(n+1,((d*u-b)*inv)%mod,mod)
    visit(0,0,1)
    if best!=MIN17 or count!=1<<17:
        raise ValueError("minimum or word coverage differs")
    print(f"m17={best} words={count}",flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke",action="store_true",
                        help="rebuild and audit every table, then rerun two representative partitions")
    smoke=parser.parse_args().smoke
    here=Path(__file__).resolve().parent
    minimum_check()
    config=shutil.which("python3-config")
    if not config:
        raise SystemExit("matching python3-config with embedding support is required")
    cpp=os.environ.get("CXX","c++")
    ldflags=shlex.split(subprocess.check_output([config,"--embed","--ldflags"],text=True))
    common=[cpp,"-O3","-std=c++17","-Wall","-Wextra"]
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1")
    with TemporaryDirectory(prefix="collatz-b6-") as t:
        tmp=Path(t)
        for source,target in (("export.cpp","export"),("audit.cpp","audit")):
            subprocess.run([*common,str(here/source),"-o",str(tmp/target)],check=True)
        subprocess.run([*common,"-I"+sysconfig.get_path("include"),str(here/"fixed_intervals.cpp"),
                        *ldflags,"-o",str(tmp/"verify")],check=True)
        grid=tmp/"validated.bin"
        with subprocess.Popen([str(tmp/"export"),"--export"],stdout=subprocess.PIPE) as proc:
            check=subprocess.run([str(tmp/"audit"),str(grid)],stdin=proc.stdout,stdout=subprocess.PIPE,check=True)
            proc.stdout.close()
            if proc.wait():
                raise RuntimeError("grid export did not complete")
        if check.stdout!=(here/"receipt.txt").read_bytes():
            raise ValueError("cover proof receipt differs")
        with grid.open("rb") as f:
            if hashlib.file_digest(f,"sha256").hexdigest()!=GRID_HASH:
                raise ValueError("verified grid hash differs")
        print(check.stdout.decode().strip(),flush=True)
        plan=(here/"jobs.txt").read_text().splitlines()
        expected=(here/"counts.txt").read_bytes().splitlines(keepends=True)
        if smoke:
            keep=[plan.index("2 0 1"),plan.index("1 54 128")]
            plan=[plan[i] for i in keep]
            expected=[expected[i] for i in keep]
        (tmp/"input.txt").write_text("\n".join(plan)+"\n")
        with (tmp/"input.txt").open("rb") as jobs,(tmp/"replay.txt").open("wb") as out:
            subprocess.run([str(tmp/"verify"),str(grid)],stdin=jobs,stdout=out,cwd=here,env=env,check=True)
        if not smoke:
            subprocess.run([sys.executable,str(here/"check_summary.py"),str(tmp/"replay.txt")],check=True)
        if (tmp/"replay.txt").read_bytes()!=b"".join(expected):
            raise ValueError("per-partition transcript differs")
        print(f"All {len(plan)} tested partitions match the archival transcript.")


if __name__=="__main__":
    main()
