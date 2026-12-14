"""Exact finite checks of the rank identity, clipping bounds and constants."""
from fractions import Fraction as F
from itertools import product, combinations
from random import Random

if not __debug__:
    raise SystemExit("Run with assertions enabled")
rng = Random(290110)

def det(a):
    if len(a) == 1:
        return a[0][0]
    return sum((-1)**i*x*det([row[:i]+row[i+1:] for row in a[1:]])
               for i,x in enumerate(a[0]) if x)

def bases(a,d):
    return [set(I) for I in combinations(range(len(a)),d)
            if det([a[i] for i in I])]

def wt(a,I):
    return sum(a[i] for i in I)

tested = accepted = cuts = 0
for m in range(3,9):
    for d in range(1,min(4,m-1)+1):
        for _ in range(48):
            a = [tuple(rng.randrange(-2,3) for _ in range(d)) for _ in range(m)]
            bs = bases(a,d)
            if not bs:
                continue
            tested += 1
            x = [rng.randrange(-2,17) for _ in range(m)]
            y = [t+rng.randrange(1,7) for t in x]
            left = max(wt(y,I) for I in bs)-min(wt(x,I) for I in bs)
            right = 0
            independent = True
            for s in range(min(x),max(y)):
                A = {i for i in range(m) if x[i]<=s}
                B = {i for i in range(m) if s<y[i]}
                rank = lambda E: max(len(E&I) for I in bs)
                right += rank(A)+rank(B)-d
                independent &= rank(A&B) == len(A&B)
                cuts += 1
            assert left == right
            if independent:
                accepted += 1
                assert left >= sum(y)-sum(x)
                # Check reanchoring in arbitrary coordinate bases.
                b = [rng.randrange(-4,16) for _ in range(m)]
                v = [u-t for u,t in zip(y,b)]
                j = b.index(max(b))
                real = [tuple(c-e for c,e in zip(row,a[j])) if i!=j else a[j]
                        for i,row in enumerate(a)]
                realbs = bases(real,d)
                weights = [-c if i!=j else 4 for i,c in enumerate(b)]
                total = min(wt(x,J) for J in bs)-max(wt(v,I) for I in bs)
                total += min(wt(weights,I) for I in realbs)
                assert total <= 4+b[j]-left
assert accepted > 50
print("Rank lists, active-independent lists, cuts",tested,accepted,cuts)

# A rational upper estimate. Both r and r/(1+2*r) increase.
assert 3**306<2**485
rho = F(485,306)
r = (5*rho-7)/7
c = r/(1+2*r)
assert c < F(10451,100000) and 35*c/(24+11*c) < F(14544,100000)
q = r/(1+r)
assert q*q/(r*(1-q*q)) == c

n = 11
paths = intervals = 0
for letters in product((0,1),repeat=n):
    E,W,G = [0],[0],[0]
    for z in letters:
        E.append(E[-1]+6+z)
        W.append(W[-1]+rho*(4+z))
        G.append(W[-1]-E[-1])
    D = E[-1]
    area2 = sum((E[i+1]-E[i])*(G[i]+G[i+1]) for i in range(n))
    def width(y):
        j = next(i for i in range(1,n+1) if G[i]>=y)
        return D-E[j-1]-(y-G[j-1])*(E[j]-E[j-1])/(G[j]-G[j-1])
    # Construct a maximal ordered profile via exact intersection with
    # w(s + a) = a, allowing a constant cumulative error at the first step.
    error = F(1,9)
    last = 0
    length = D
    legs = []
    increments = []
    for t in range(6):
        past = sum(legs)-error
        j = next(i for i in range(1,n+1) if W[i]>=D+past)
        H = G[j-1]+(G[j]-G[j-1])*(D+past-W[j-1])/(W[j]-W[j-1])
        length = H-past
        assert 0<length<=(legs[-1] if legs else D)
        legs.append(length)
        s = max(0,sum(legs)-error)
        assert width(s)==length and s-last<=length
        assert width(last)-width(s)>=(s-last)/r
        increments.append(s-last)
        last = s
        intervals += 1
    assert sum(legs)-sum(increments) <= error
    assert sum(d*d for d in increments)<=c*area2
    paths += 1
print("Piecewise linear profiles and intervals",paths,intervals)

tested = 0
for D in range(1,21):
    for M in range(1,6):
        for vals in combinations(range(0,D+M+1),M):
            # Check cumulative trimming never takes more than the allowance.
            error = 5
            a = sorted(vals,reverse=True)
            partial = [max(0,sum(a[:k])-error) for k in range(M+1)]
            d = [v-u for u,v in zip(partial,partial[1:])]
            assert all(0<=x<=y for x,y in zip(d,a))
            assert sum(a)-sum(d)<=error
            tested += 1
print("Cumulative truncations",tested)
