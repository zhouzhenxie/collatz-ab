"""Verify completeness and exact survivor slopes for a partial B7 checkpoint directory."""
from pathlib import Path
import argparse
import re
from collections import Counter

parser=argparse.ArgumentParser()
parser.add_argument("directory",type=Path)
args=parser.parse_args()
jobs=[(c,0,1) for c in range(3,8)]+[(2,i,128) for i in range(128)]
counts=Counter()
survivors=[]
for c,shard,total in jobs:
    output=args.directory/("c%d_%03dof%d.done"%(c,shard,total))
    rows=output.read_text().splitlines()
    summaries=[r for r in rows if r.startswith("c=")]
    assert len(summaries)==1
    m=re.fullmatch(r"c=(\d+) shard=(\d+)/(\d+) first=(\d+) refined=(\d+) near=(\d+) nodes ([ 0-9]+)",summaries[0])
    assert m and list(map(int,m.groups()[:3]))==[c,shard,total]
    edge_count,refined,near=map(int,m.groups()[3:6])
    by_depth=list(map(int,m.group(7).split()))
    assert by_depth[0]==1 and by_depth[1]==len(range(shard,edge_count,total))
    near_rows=[r for r in rows if r.startswith('near ')]
    assert len(near_rows)==near
    counts['near']+=near
    counts['refined']+=refined
    counts['visited']+=sum(by_depth)
    for row in near_rows:
        items=row.split()
        assert int(items[1])==c
        num,k=c,0
        span=0;pos=c;neg=0
        for item in items[2:]:
            l,b,weight=map(int,item.split(','))
            assert 0<=b<=l and l>0 and weight
            k+=6*l+b
            num=num*3**(4*l+b)+(weight<<k)
            span+=l
            pos+=max(0,weight);neg+=max(0,-weight)
        assert pos==neg==7 and span>=17 and num!=0
        assert abs(num)*22265218824390426280160580303<=28*(1<<k)
        survivors.append((span,num,k,row))
print(len(jobs), "complete jobs",dict(counts))
for candidate in survivors:
    print(candidate)
