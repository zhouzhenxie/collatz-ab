"""Finite checks for covering return sources. Standard library only."""
from fractions import Fraction as F
from itertools import combinations
from math import ceil
from random import Random

assert __debug__, "Run without -O"
assert 3**200 < 2**317 and 3**10000 > 2**15849
g0,g1=5*F(15849,10000)-7,F(925,1000)
d0,d1=g0/(6+g0),g1/(6+g1)
assert 2*(6+g1)-F(1497,100)*g1>0
for q,c in ((14,1),(22,2),(29,3)):
    assert c<d0*q<=d1*q<c+1
print("Numerical margins and repeated slots",14,22,29)

def word(v,start,D):
    return (v>>start)&((1<<D)-1)

def mismatches(v,start,a,D):
    return (word(v,start,D)^word(v,start+a,D)).bit_count()

def mask(t,D):
    return ((1<<D)-1)<<t

# All words, all return pairs of the same length, signed target order
# unrestricted, error determined separately from each comparison.
n=10
count=overlap=0
for D in range(1,n):
    intervals=[(t,a) for t in range(1,n-D+1) for a in range(1,t+1)]
    for (t,a),(u,b) in combinations(intervals,2):
        if a==b: continue
        h=min(a,b)
        K=mask(t,D)&mask(u,D)
        targets=mask(t,D)|mask(u,D)|(K>>h)
        assert targets.bit_count()>=D+min(D,a,b)
        count+=1
        if not K: continue
        for v in range(1<<n):
            err=mismatches(v,t-a,a,D)+mismatches(v,u-b,b,D)
            assert (((v<<a)^(v<<b))&K).bit_count()<=err
            overlap+=1
print("Two-distance covers",count,"overlap error comparisons",overlap)

# Use a packed bit word to enumerate all returns, without assumptions
# about how often matches occur. A longest member is retained per box.
def test_boxes(v,n,C,L,M,k):
    boxes={}
    data=[]
    for D in range(L,2*L+1):
        for s in range(min(2*C*L,n-D)):
            for a in range(1,n-D-s+1):
                if mismatches(v,s,a,D)>k: continue
                cell=(s*M//L,a*M//L)
                val=(D,s,a)
                data.append((cell,val))
                if cell not in boxes or val>boxes[cell]:
                    boxes[cell]=val
    bad={a for _,_,a in boxes.values()}
    for Y in range(1,n):
        assert L*sum(a<=Y for a in bad)<=2*C*M*(L+M*Y)
    checked=0
    for cell,(D,s,a) in data:
        if a in bad: continue
        E,t,b=boxes[cell]
        assert E>=D and b!=a
        z=max(s,t)
        e=min(s+D,t+E)
        p=abs(a-b)
        assert p*M<=L and (D-(e-z-p))*M<=2*L
        assert mismatches(v,z,p,e-z-p)<=2*k
        for T in (s,s+D//2,s+D):
            kept=max(0,min(e,T)-z-p)
            assert M*(T-s-kept)<=2*L
        checked+=1
    return checked

total=0
rng=Random(291)
for period in [1,2,5,11]:
    base=rng.getrandbits(period)
    v=sum(base<<i for i in range(0,150,period))
    for i in range(5):
        v^=1<<rng.randrange(150)
    total+=test_boxes(v,150,2,21,4,2)
assert total>10000
print("Longest-box source reductions",total)
