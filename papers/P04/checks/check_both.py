"""Exact inequalities and deterministic orbit examples for both.tex."""
from fractions import Fraction as F
from math import isqrt, lcm
from functools import lru_cache
from random import Random

if not __debug__:
    raise RuntimeError("Assertions required")

assert 3**10000 > 2**15849 and 3**200 < 2**317
rho = F(15849, 10000)
rows = [ # m, q, D0, 100c, depth, integer upper bound on Z
    (2, 11, 6, 1770, 2, 3),
    (2, 19, 16, 2420, 3, 35),
    (2, 29, 33, 2880, 4, 2272),
    (2, 41, 60, 3150, 5, 1305921),
    (2, 55, 96, 3240, 6, 6509980969),
    (3, 21, 12, 940, 2, 1),
    (4, 9, 12, 605, 1, 1),
    (5, 11, 12, 420, 1, 1),
    (6, 13, 12, 235, 1, 1),
    (7, 15, 12, 50, 1, 1),
]


@lru_cache(None)
def parent_bound(s, g):
    """At most s columns among g disjoint nontrivial splits."""
    if not g:
        return F(1)
    return max((F(t*t//4,t)*parent_bound(s-t, g-1)
                for t in range(2,s-2*g+3)), default=F(0))


def minor_bound(h, r):
    """Largest bound on the square of a signed minor across ranks."""
    best = F(0)
    for s in range(1,r+1):
        dp = {0: F(s)}
        for stage in range(2*h):
            level = 1 + stage//2
            after = {}
            for k, partial in dp.items():
                for g in range(1+min(level,s-1-k)):
                    weight = partial*parent_bound(s,g)
                    after[k+g] = max(weight,after.get(k+g,0))
            dp = after
        best = max(best,dp[s-1])
    return best


def bounds(m, q, D, c100, h, cap):
    K = q-h
    if m == 2:
        r = 1+h*(h+1)
        assert K == h+r
        bound = minor_bound(h, r)
        assert isqrt(bound.numerator // bound.denominator) == cap
        saving = F(585*(h+1), 1000)
        for s in range(h+1):
            amin = s + int(s == h)
            assert F(585*amin, 1000)+rho*(h-s) >= saving
    else:
        assert K == h+2*m**h-1 and cap == 1
        saving = F(117*h, 100)
        for b in range(K-h+1):
            for s in range(h+1):
                amin = 0 if not s else (2 if s == 1 else max(2, 4-b))
                assert F(585*amin, 1000)+rho*(h-s)+F(585*b, 1000) >= saving
    assert 81**D > (cap+1)*64**D
    low = (6+4*rho)*h - F(925*K, 1000) + saving
    # Round the margin down to a hundredth of a bit.
    margin = int(100*(low-F(c100, 100))*D)
    assert margin > 0
    assert F(19*cap*81**D,15*(81**D-64**D))**100 < 2**margin


def first_relation(columns):
    """Dependence by column elimination, clearing rational denominators."""
    pivots = {}
    n = len(columns)
    for i, col in enumerate(columns):
        w = list(map(F, col)) + [F(i == j) for j in range(n)]
        for p, row in pivots.items():
            if w[p]:
                w = [a-w[p]*b for a, b in zip(w, row)]
        p = next((p for p in range(len(col)) if w[p]), None)
        if p is None:
            den = lcm(*(a.denominator for a in w[-n:]))
            return [int(a*den) for a in w[-n:]]
        pivots[p] = [a/w[p] for a in w]
    raise ArithmeticError("No relation")


def sample(row, labels, tiles):
    m, q, D, c100, h, cap = row
    cols = []
    for j in range(h, q-h+1):
        # Both full groups are used, independently of which is smaller.
        col = []
        for part in (labels[j-h:j][::-1], labels[j:j+h]):
            if m == 2:
                col += [part[l] == b and sum(part[:l]) == s
                        for l in range(h) for s in range(l+1) for b in (0, 1)]
            else:
                code = sum(a*m**i for i, a in enumerate(part))
                col += [code == i for i in range(m**h)]
        cols.append(col)
    z = first_relation(cols)
    assert 0 < max(map(abs, z)) <= cap
    for values in zip(*cols):
        assert not sum(a*b for a, b in zip(z, values))
    data = []
    for tile in tiles:
        p, d, t = 1, 1, 0
        for bit in tile:
            P, Q, T = [(81, 64, 65), (243, 128, 211)][bit]
            p, d, t = p*P, d*Q, P*t+T*d
        data.append((p, d, t))
    # Lift the initial class backwards, one tile at a time.
    x, modulus = 0, 1
    for a in labels[::-1]:
        p, d, t = data[a]
        modulus *= d
        x = (d*x-t)*pow(p, -1, modulus) % modulus
    assert x**100 > 2**(c100*D)
    X, P, Q = [x], [1], [1]
    for a in labels:
        p, d, t = data[a]
        x, rem = divmod(p*x+t, d)
        assert not rem
        X.append(x)
        P.append(P[-1]*p)
        Q.append(Q[-1]*d)
    J = [i+h for i, a in enumerate(z) if a]
    left = min(P[j]//P[j-h] for j in J)
    right = min(Q[j+h]//Q[j] for j in J)
    Y = sum(a*b for a, b in zip(z, X[h:]))
    assert Y and Y % (left*right) == 0


rng = Random(73128)
for row in rows:
    bounds(*row)
    m, q, D, _, _, _ = row
    for case in range(9):
        labels = [rng.randrange(m) for _ in range(q)] if case else [0]*q
        tiles = [[rng.randrange(2) for _ in range(D)] for _ in range(m)]
        if case <= 2:
            tiles[0] = [0]*D
            tiles[-1] = [1]*D
        sample(row, labels, tiles)
print("Centered split bounds: 3 35 2272 1305921 6509980969")
print("Both directions: 10 exact table checks, 90 integer orbit tests.")
