"""Finite algebra checks for varying ranges and the projection bound.

The asymptotic conclusion uses the proof, not these tests.
"""
from fractions import Fraction as Q
from itertools import product, combinations
from math import comb, prod
from random import Random

def v3(z):
    assert z
    def ord3(a):
        t=0
        while a%3 == 0:
            a//=3
            t+=1
        return t
    return ord3(z.numerator)-ord3(z.denominator)

def det(cols):
    if not cols:
        return 1
    return sum((-1)**i*c[0]*det([d[1:] for j,d in enumerate(cols) if j!=i])
               for i,c in enumerate(cols))

trials=0
rng=Random(512761)
for r in (1,2,3):
    for m in range(r,6):
        for _ in range(16):
            vs=[tuple(rng.randrange(-3,4) for q in range(r)) for j in range(m)]
            cs=sorted([rng.randrange(1,5) for j in range(m)],reverse=True)
            points={tuple(sum(v[i]*a for v,a in zip(vs,t)) for i in range(r))
                    for t in product(*(range(c) for c in cs))}
            rays=[tuple(a*c for a in v) for v,c in zip(vs,cs)]
            rays.extend(tuple(int(i==j) for i in range(r)) for j in range(r))
            volume=sum(abs(det(list(g))) for g in combinations(rays,r))
            L=max([1]+[sum(map(abs,v)) for v in vs])
            assert len(points)<=volume<=comb(m+r,r)*L**r*prod(cs[:r])
            trials+=1

# Every choice of earlier occupied layers, for all short exponent words.
gains=0
for es in product((1,2,6),repeat=5):
    z=[Q(0)]
    d=1
    for i,e in enumerate(es):
        z.append(z[-1]+Q(d,3**(i+1)))
        d*=2**e
    for j in range(2,6):
        for k in range(1,j):
            for roots in combinations(range(1,j),k):
                lead=prod(z[j]-z[i] for i in roots)
                for w in range(min(roots)):
                    other=prod(z[w]-z[i] for i in roots)
                    assert v3(other/lead)==sum(j-i for i in roots)>=k*(k+1)//2
                    gains+=1

# Last differing digit gives a strict ternary test, including equality
# of the threshold with the alphabet size.
moments=0
for es in product((1,2,3),repeat=3):
    z=[Q(0)]
    d=1
    for i,e in enumerate(es):
        z.append(z[-1]+Q(d,3**(i+1)))
        d*=2**e
    for ks in ((2,2,1),(2,1,1)):
        sums=set()
        for a in product(*(range(3**(k*(k+1)//2)) for k in ks)):
            signature=tuple(sum(a[i]*(z[i+1]**l-z[i]**l) for i in range(3))
                            for l in (1,2))
            assert signature not in sums
            sums.add(signature)
            moments+=1

# Rational enclosure of ln(3), using the positive series for atanh(1/2).
lo=2*sum(Q(1,2**j*j) for j in range(1,40,2))
hi=lo+Q(2,2**41*41)*Q(4,3)
assert Q(1482,1000)**2<2*lo<2*hi<Q(1483,1000)**2
print('Varying ranges: zonotopes, ternary gains, digit lists, coefficient upper bound',
      trials,gains,moments,'1.483')
