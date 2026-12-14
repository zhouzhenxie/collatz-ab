"""Verify finite parts of the attainable loss proof. No effective error term."""
from functools import lru_cache
from fractions import Fraction
from itertools import product
from math import prod

if not __debug__:
    raise SystemExit("Run without -O")

def digits(z, b):
    a = []
    while z:
        z, d = divmod(z, b)
        a.append(d)
    return tuple(reversed(a))

def losses(a, b, radius, with_flip):
    d = len(a)
    bad = loss = 0
    for length in range(1, d + 1):
        W = [a[i:i + length] for i in range(d + 1 - length)]
        n = len(W)
        graph = [0] * n
        for i, w in enumerate(W):
            for j, v in enumerate(W[:i]):
                if (sum(x != y for x,y in zip(w,v)) <= radius or
                    with_flip and sum(x+y != b-1 for x,y in zip(w,v)) <= radius):
                    graph[i] |= 1 << j
                    graph[j] |= 1 << i
        kept = sum(1 << i for i in range(n) if graph[i] & ((1 << i)-1) == 0)
        assert all(not (kept & graph[i]) for i in range(n) if kept >> i & 1)
        bad += n - kept.bit_count()
        @lru_cache(None)
        def independent(m):
            if not m:
                return 0
            k = (m & -m).bit_length()-1
            rest = m ^ (1 << k)
            return max(independent(rest), 1+independent(rest & ~graph[k]))
        loss += n - independent((1 << n)-1)
    assert loss <= bad
    return loss, bad

cases = 0
for b, maxlen in [(2, 7), (3, 5)]:
    for d in range(1, maxlen+1):
        for a in product(range(b), repeat=d):
            if a[0] == 0:
                continue
            n = next(i for i, x in enumerate(reversed(a)) if x != 0)
            table = {(s,f): losses(a,b,s,f) for s in range(3) for f in (0,1)}
            for s,f in table:
                l, u = table[s,f]
                assert n*(n-1)//2 <= l <= u <= d*(d+1)//2
                assert l <= table[2,1][0] and u <= table[2,1][1]
                cases += 1
print("Exact interval deletion counts and complemented targets", cases)

def floor_log(v, b):
    n, p = 0, 1
    while p*b <= v:
        n, p = n+1, p*b
    return n

cases = 0
for bases in ((2,3,5), (4,9,7), (6,35,11)):
    # T a multiple of 8 and denominator 8 make every exponent exact.
    for a in range(9):
        for b in range(9-a):
            w = (a,b,8-a-b)
            for t in (1,4,32):
                powers = [floor_log(1 << (t*x), base) for x,base in zip(w,bases)]
                z = prod(base**n for base,n in zip(bases,powers))
                assert z <= 2**(8*t) < z*prod(bases)
                for n,base in zip(powers,bases):
                    assert z % base**n == 0 and z % base**(n+1)
                    d = floor_log(z,base)+1
                    assert Fraction(n*(n-1), d*(d+1)) <= Fraction(n,d)**2
                cases += 1
print("Coprime constructions including zero and residual weights", cases)
