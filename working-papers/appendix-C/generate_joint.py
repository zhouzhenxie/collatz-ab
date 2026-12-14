"""Regenerate positive integer weights for the joint estimates. Adapted from phase 4."""
from functools import cache
from itertools import combinations_with_replacement as combs, product
from json import dumps
from math import isqrt
from pathlib import Path
from sys import argv

if not __debug__:
    raise SystemExit("Run without -O.")

UNITS=(1,2,4,5,7,8)
DEN=100000
STATES=list(combs(range(5),8))
INDEX={s:i for i,s in enumerate(STATES)}


@cache
def actions(a,b):
    # A common unit scales the target, and preserves the set {3,6}.
    # For the generator only, reduce the group of units by that symmetry.
    rows=set()
    for c in combs(UNITS,a):
        canonical=min(tuple(sorted(x*k%9 for x in c)) for k in UNITS)
        if c!=canonical:
            continue
        for d in combs((3,6),b):
            bins=[{} for _ in range(9)]
            for bits in product((0,1),repeat=a+b):
                residue=sum(t*y for t,y in zip(c+d,bits))%9
                row=bins[residue]
                i,j=sum(bits[:a]),sum(bits[a:])
                row[i,j]=row.get((i,j),0)+1
            rows.update(tuple(sorted(row.items())) for row in bins if row)
    # Dominated rows give weaker inequalities for positive vectors.
    kept=[]
    for row in sorted(rows,key=lambda row:-sum(w for _,w in row)):
        if not any(all(d.get(k,0)>=w for k,w in row) for d in kept):
            kept.append(dict(row))
    return kept


def table(p,q):
    out=[]
    for s in STATES:
        a,b=s.count(0),s.count(1)
        tail=tuple(x-2 for x in s[a+b:])
        options=[]
        for row in actions(a,b):
            terms=[]
            for (i,j),w in row.items():
                t=tuple(sorted(tail+(2,)*(a-i)+(3,)*(i+b-j)+(4,)*j))
                terms.append((INDEX[t],w*p**(a+b-i-j)*q**(i+j)))
            options.append(terms)
        out.append(options)
    return out


def make(p,q,bound):
    T=table(p,q)
    scales=[DEN**(8-s.count(0)-s.count(1)) for s in STATES]
    v=[10**24]*len(STATES)
    for step in range(160):
        u=[r*max(sum(w*v[i] for i,w in action) for action in row)
           for row,r in zip(T,scales)]
        if all(y*bound*bound*DEN**6>x for x,y in zip(u,v)):
            print('Generated a verified vector at iteration',step,'for',p,q,bound)
            return v
        v=[isqrt(x*y*10**24//u[0]) for x,y in zip(u,v)]
    raise AssertionError('Insufficient iterations')


if __name__=='__main__':
    data=[make(52670,47332,60705),make(88581,86808,165530),make(53860,46141,60678)]
    path=Path(argv[1]) if len(argv)>1 else Path('joint_trits.json')
    path.write_text(dumps(data)+'\n',encoding='utf-8')
