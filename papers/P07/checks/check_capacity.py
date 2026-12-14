"""Checks for truncated moment records and exact small relations."""
from fractions import Fraction as Q
from itertools import product
from math import prod


def nodes(es):
    z, d = [Q(0)], 1
    for j, e in enumerate(es):
        z.append(z[-1]+Q(d, 3**(j+1)))
        d <<= e
    return z


records = 0
for es in product((1, 3), repeat=4):
    z = nodes(es)
    ks = (2, 1, 1, 1)
    cs = [3**(k*(k+1)//2) for k in ks]
    seen = set()
    for a in product(*(range(c) for c in cs)):
        row = []
        for l in range(1,ks[0]+1):
            suffix = max(j for j in range(1,5) if ks[j-1]>=l)
            t = sum(a[i]*(z[i+1]**l-z[i]**l) for i in range(suffix))*3**(l*suffix)
            assert t.denominator==1
            row.append(int(t))
        seen.add(tuple(row))
        records += 1
    assert len(seen)==prod(cs)

# On a pure exponent-one run, z_j=1-(2/3)^j. The polynomial
# prod_{l=0}^k (3^l x-2^l) annihilates all moments through k.
# The coefficient bound can be attained by further multiplication:
# using (x^2-1) instead of (x-1) separates the equal extremal terms
# for k=1. For larger k we check only vanishing and the terminal term.
checks=0
for k in range(1, 7):
    p=[1]
    for l in range(1,k+1):
        p=[-2**l*i+3**l*j for i,j in zip(p+[0],[0]+p)]
    b=[-a for a in p]+p
    z=nodes([1]*(len(b)-1))
    for l in range(k+1):
        assert sum(a*t**l for a,t in zip(b,z))==0
    D=3**(k*(k+1)//2)
    assert b[-1]==D
    if k==1:
        assert max(map(abs,b))==D
    checks+=1

# The exact collision count bound is strictly smaller than the alphabet
# size in these explicit cases with A=1.
for m,k in ((100,1),(2000,2),(100000,3)):
    D=3**(k*(k+1)//2)
    assert ((m+2)*D)**(k+1)*D**m < (D+1)**(m+1)
print('Truncated records, zero moments and finite pigeonhole examples',records,checks,3)
