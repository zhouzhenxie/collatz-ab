"""Require every order-six root partition exactly once and no exact hit."""

from pathlib import Path
import re
import sys


def main():
    base=Path(__file__).resolve().parent
    expected={(c,0,1) for c in range(2,7)}|{(1,j,128) for j in range(128)}
    jobs=[tuple(map(int,line.split())) for line in (base/"jobs.txt").read_text().splitlines()]
    if len(jobs)!=133 or set(jobs)!=expected:
        raise ValueError("incomplete job plan")
    data=Path(sys.argv[1]).read_text().splitlines()
    if len(data)!=len(jobs):
        raise ValueError(f"expected 133 records; found {len(data)}")
    totals=[0]*5
    first_edges={}
    pattern=r"h=6 last=(\d+) shard=(\d+)/(\d+) edges=(\d+) nodes=(\d+) refined=(\d+) terminal=(\d+) audits=(\d+) hits=(\d+)"
    for job,row in zip(jobs,data):
        match=re.fullmatch(pattern,row)
        if match is None:
            raise ValueError(f"invalid result row: {row!r}")
        values=list(map(int,match.groups()))
        if tuple(values[:3])!=job or values[-1]!=0:
            raise ValueError(f"wrong or nonempty result for {job}")
        first_edges.setdefault(job[0],set()).add(values[3])
        totals=[a+b for a,b in zip(totals,values[4:])]
    if any(len(v)!=1 for v in first_edges.values()):
        raise ValueError("inconsistent root partition")
    print("jobs=133 nodes={} refinements={} exact_terminal={} sampled_audits={} hits={}".format(*totals))
    print("root_edge_counts",[(k,next(iter(first_edges[k]))) for k in sorted(first_edges)])


if __name__=="__main__":
    main()
