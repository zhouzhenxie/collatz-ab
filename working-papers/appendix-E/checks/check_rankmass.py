"""Finite checks of basis width, prime thresholds and local area estimates.
No finite calculation is used to infer a threshold in the Subspace Theorem.
"""
from fractions import Fraction as F
from itertools import combinations, permutations, product

if not __debug__:
    raise SystemExit("Run without -O")

def rank(rows):
    a = [[F(v) for v in row] for row in rows]
    r = 0
    for c in range(3):
        j = next((i for i in range(r, len(a)) if a[i][c]), None)
        if j is None:
            continue
        a[r],a[j] = a[j],a[r]
        for i in range(r+1, len(a)):
            a[i] = [a[i][k] - a[r][k]*a[i][c]/a[r][c] for k in range(3)]
        r += 1
    return r

rows = list(product((0,1), repeat=3))[1:]
ranks = [rank(rows[i] for i in range(7) if m>>i & 1) for m in range(128)]
full = 127
d = ranks[full]
bases = [[i for i in range(7) if m>>i&1] for m in range(128) if
         ranks[m] == d == m.bit_count()]
cases = hits = 0
for order in permutations(range(7)):
    for weights in [(0,1,2,3,4,5,6), (0,0,1,4,4,5,8), (-3,-1,-1,0,3,3,4)]:
        # The half-open weight bands have width 3 in these integer units.
        w = {order[k]: v for k,v in enumerate(weights)}
        ss = [sum(w[i] for i in X) for X in bases]
        width = max(ss)-min(ss)
        valid = True
        total = 0
        for k in range(min(weights),max(weights)+1):
            lt = sum(1<<i for i in range(7) if w[i]<k)
            total += ranks[lt]+ranks[full^lt]-d
            band = sum(1<<i for i in range(7) if k<=w[i]<k+3)
            valid &= ranks[band] == band.bit_count()
        assert total == width
        if valid:
            assert 3*(len(rows)-d) <= width
            hits += 1
        cases += 1
assert hits
print("Exact rational basis-width comparisons, independent-band cases",cases,hits)

def ordp(n,p):
    assert n
    v = 0
    while n%p == 0:
        v += 1
        n //= p
    return v

def order(x,p):
    return ordp(x.numerator,p)-ordp(x.denominator,p)

def threshold(x,factor):
    return max(-(order(x,p)//d) for p,d in factor.items())

def base(factor):
    z = 1
    for p,d in factor.items():
        z *= p**d
    return z

cases = 0
for S,T in (({2:1},{3:1}),({2:2,3:1},{5:2,7:1}),({2:1,7:3},{3:4})):
    A, B = base(S),base(T)
    labels = []
    for i,j,n in product(range(-2,3),range(-2,3),(1,2,3,5,7,12,14,45)):
        x = n*F(A)**i*F(B)**j
        u, v = threshold(x,S),threshold(x,T)
        for a,b in product((-1,0,1), repeat=2):
            test = x*F(A)**(u+a)*F(B)**(v+b)
            assert (test.denominator == 1) == (a>=0 and b>=0)
        labels.append((x,u,v))
    u0,v0 = min(y[1] for y in labels)-1,min(y[2] for y in labels)-1
    data = []
    for x,u,v in labels:
        z = x*F(A)**u0*F(B)**v0-13
        U,V = u-u0,v-v0
        assert (threshold(z,S),threshold(z,T)) == (U,V)
        assert (z*A**U*B**V).denominator == 1
        data.append((z,U,V))
        cases += 1
    for (x,u,v),(y,p,q) in combinations(data,2):
        if x != y:
            assert abs(x-y)*A**max(u,p)*B**max(v,q) >= 1
print("Prime-threshold checks including composite bases",cases)

# Strip cost in one tile. The three slacks change by at most
# 4Mt. Each strip cuts a tile in area at most 2Mt*(t/6).
# Large triangles have area at least (Mt)^2/2 within the enlarged
# square of side 4Mt, so at most 32 can meet a tile.
for k in range(1,31):
    M = 1<<k
    assert F(16*M,3)-4*M>F(1,3)
    total = 32*M
    for i in range(k+1):
        s = F(2**i,2)
        count = 2*(4*M/s)+3  # local bound plus two exceptions
        area = F(1,2)*((2*s-F(1,2))**2-max(2*s-1,0)**2)
        assert area <= s
        total += count*area
    assert total <= 54*M*k
print("Dyadic one-tile strip budgets",30)
