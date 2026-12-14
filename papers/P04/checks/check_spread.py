"""Test disjoint target coverage and the uncovered source interval."""
from fractions import Fraction as F
from itertools import combinations
g,lam=F(925,1000),F(5849,10000)
assert 12+lam-F(136,10)*g>0 and 13*g-12<lam/23
assert 3**10000>2**15849 and 3**200<2**317
cases=0
for D in range(1,10):
    J=[(t-a,a,t) for t in range(D,4*D+1) for a in range(D,t+1)]
    for (s,a,t),(r,b,u) in combinations(J,2):
        if a==b and abs(t-u)<D:continue
        h=min(D,max(abs(a-b),abs(s-r),abs(t-u)))
        z=min(s,r)
        m=(1<<D)-1
        x,y=m<<t,m<<u
        cover=x|y|((x&y)>>min(a,b))
        assert cover.bit_count()==2*D
        assert not (cover & ((1<<h)-1)<<z)
        cases+=1
print("Two-return spread tests",cases)
