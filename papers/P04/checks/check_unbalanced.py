"""Exact checks of the bounds and sample congruences in unbalanced.tex."""
from fractions import Fraction as F
from itertools import product

if not __debug__:
    raise RuntimeError("Assertions required.")

T, H = F(".133"), F("5.401")
A = 1-T*(1+T)
assert 3**200 < 2**317 and 81**3 > 2*64**3
assert F(".34") < 6*T and F(".925") < 7*T
# 1+4*2^(-5.4v) < 2^(.001v), v>=24
assert (2**20+4)**1000 < 2**20001
assert H + (1+T)*7 < 14
assert H + T*14 + F(".925") + (1+T)*7 < 17
assert 7+3+F(".925")+(1+T)*7 < 20
assert 3 + (14+F("1.86")+3+20)/6 < 10
assert 4 + (15+2*F("1.86")+3+F("4.3"))/6 < 10
assert (F(1, 3)-T*F(".96"))*24 > 4 and 17*2**4 > 2*81

# All inequalities are affine, so it suffices to test the vertices.
for beta in (0, 1):
    e, g = 6+beta, F(".34")+F(".585")*beta
    for q in (0, 2, 7):
        delta = F(".60")+F(".18")*q-F(".39")*beta
        assert ((1+T)*(H+g+T*q)-e)/A < delta
        assert H+g+T*delta+(1+T)*q < 15
        d1 = (delta+g)/(1-T)
        d = (d1+g)/(1-T)
        assert d1 < 3 and d < F("4.3")
        if q >= 2:
            assert d1 < q
        if q <= 2:
            assert d < F("2.13")+F(".94")*beta
    assert (2+T)*(F("2.13")+F(".94")*beta)+F(2,24) < e
    for delta in (0, 2):
        d1 = (delta+g)/(1-T)
        d = (d1+g)/(1-T)
        lower = (e-H-g+delta)/T-delta
        assert lower > d
        assert A*lower-(1+T)*(d1+g)-T*e > F(".026")
print("All affine bounds verified.")

def affine(w):
    p, d, t = 1, 1, 0
    for letter in w:
        a, b, c = (81,64,65) if letter == "A" else (243,128,211)
        p, d, t = a*p, b*d, a*t+c*d
    return p, d, t

def test(U, V, r):
    p, d, _ = affine(U)
    _, D, _ = affine(V)
    pieces = [V+U*m for m in r] + [V]
    P, M, B = affine("".join(pieces))
    x = -B*pow(P,-1,M) % M
    starts = []
    for w in pieces:
        starts.append(x)
        a, b, c = affine(w)
        x, rem = divmod(a*x+c,b)
        assert not rem
    assert len({y % D for y in starts}) == 1
    R = max(r)
    a, b, c = [p**(R-i)*d**i for i in r]
    z = [b-c,c-a,a-b]
    S = sum(t*y for t,y in zip(z,starts))
    assert S % (D*D) == 0
    if r[0] == r[1]:
        assert (starts[1]-starts[0]) % (D*D) == 0
    for i,j in ((1,2),(1,3),(2,3)):
        assert (starts[j]-starts[i]) % (p**min(r[i-1],r[j-1])*D) == 0

for U,V in [("B","A"*24),("A","BA"*12),("ABB","AB"*13),("AB","B"*24)]:
    for r in product(range(5),repeat=3):
        test(U,V,r)
print("500 sample determinant and common-context congruences verified.")
