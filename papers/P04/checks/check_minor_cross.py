from fractions import Fraction as F
from itertools import product
from math import isqrt

def evens(s,g):
    if not g: return F(s == 0)
    a,b = divmod(s//2,g)
    return F(a**(g-b)*(a+1)**b,2**g)

def group(s,g):
    if not g: return F(1)
    if s < 2*g: return F(0)
    if s % 2 == 0: return evens(s,g)
    return max(F(t*t//4,t)*evens(s-t,g-1)
               for t in range(3,s-2*g+3,2))

def side(h,s):
    weights=[group(s,g) for g in range(h+1)]
    best={}
    for v in product(*(range(l+1) for l in range(1,h+1))):
        a=sum(v)
        if a>s-1: continue
        u=1
        for g in v: u*=weights[g]
        best[a]=max(best.get(a,0),u)
    return s*max(y*best.get(s-1-x,0) for x,y in best.items())

for h,want in enumerate([3,35,2272,1305921,6509980969],2):
    bound=max(side(h,s) for s in range(1,2+h*(h+1)))
    assert isqrt(int(bound)) == want
    print(h,want)
