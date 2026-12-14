"""Checkpointed complete B7 roots of latest weight 2 through 7. Rerun this file to resume interrupted jobs."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from queue import Queue, Empty
import os
import subprocess
import sys
import time

root = Path(__file__).resolve().parent
out = root / "checkpoints"
out.mkdir(exist_ok=True)
queue = Queue()
# Every first-step edge of the largest root is in exactly one of the shards.
jobs = [(last, 0, 1) for last in range(3, 8)]
jobs += [(2, shard, 128) for shard in range(128)]
for job in jobs:
    if not (out / ("c%d_%03dof%d.done" % job)).exists():
        queue.put(job)

def worker(_):
    proc = subprocess.Popen([root/"b7_batch","2","0","1","7","resident"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    try:
        while True:
            try:
                job=queue.get_nowait()
            except Empty:
                break
            dst=out / ("c%d_%03dof%d.done" % job)
            tmp=dst.with_suffix(".partial")
            start=time.monotonic()
            proc.stdin.write("%d %d %d\n" % job)
            proc.stdin.flush()
            with tmp.open("w") as f:
                while True:
                    line=proc.stdout.readline()
                    if not line:
                        raise RuntimeError(f"verifier exit {proc.poll()} at {job}")
                    f.write(line)
                    if line.startswith("c="):
                        break
                f.write("wall_seconds %.3f\n" % (time.monotonic()-start))
            os.replace(tmp,dst)
    finally:
        proc.stdin.close()
        if proc.wait()!=0:
            raise RuntimeError(f"verifier exit {proc.returncode}")

if __name__=="__main__":
    workers=int(sys.argv[1]) if len(sys.argv)>1 else 1
    if not 1<=workers<=4:
        raise SystemExit("requested CPU bound is four")
    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(worker,range(workers)))
    print("finished",len(list(out.glob("*.done"))),"of",len(jobs))
