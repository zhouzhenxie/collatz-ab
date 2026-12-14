"""Finite checks of the determinant identity and the count threshold.
The transcendence estimate in slopegap.tex is mathematical, not a numerical test.
"""
from itertools import product
from math import gcd

assert (3**4)**3 > 2**19
pairs = 0
for h1,h2,d1,d2 in product(range(-6,7),repeat=4):
    if gcd(h1,h2)!=1 or h1*d2==h2*d1:
        continue
    for g1,g2 in [(5,17),(23,61)]:
        assert h1*(g1*d1+g2*d2)-d1*(g1*h1+g2*h2)==g2*(h1*d2-h2*d1)
    pairs += 1

cases = 0
for k in (2,3,4):
    D = 128
    for diff in range(0,22):
        criterion = 3**diff > k**12
        ok = True
        for h1,h2 in product(range(-3*k,3*k+1),repeat=2):
            if h1==h2==0:
                continue
            a=6*D*(h1+h2)+h2*diff
            b=4*D*(h1+h2)+h2*diff
            assert a-b==2*D*(h1+h2)
            numerator=2**max(a,0)*3**max(-b,0)
            denominator=2**max(-a,0)*3**max(b,0)
            ok &= max(numerator,denominator)>k**12
            cases += 1
        assert ok==criterion
for L in range(1,201):
    for n in range(1,L+1):
        assert (L//n)*n**4 <= L**4

print("Primitive determinant cases",pairs)
print("Equal-length height cases",cases)
