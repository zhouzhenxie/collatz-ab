"""Exact checks of partial periods, interval parsing and explicit constants.

These are finite tests. The bounds from the height inequality require proof.
"""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product

if not __debug__:
    raise RuntimeError('Run with assertions enabled.')


@lru_cache(None)
def affine(w):
    p = d = 1
    t = z = 0
    for letter in w:
        a, b, c = (81, 64, 4) if letter == 'A' else (243, 128, 27)
        t = a*t + d*c
        z += d*(5*b//64)
        p *= a
        d *= b
    return p, d, t, z


def words(start, stop):
    for n in range(start, stop+1):
        for w in product('AB', repeat=n):
            yield ''.join(w)


def periodic_test():
    count = 0
    for T in words(1, 5):
        p, d, t, z = affine(T)
        s, e = Q(t, p-d), Q(z, d-1)
        for prefix in words(0, 4):
            P, D, u, _ = affine(prefix)
            r = (-u*pow(P, -1, D)) % D
            beta = -(u+D*s)/P
            assert Q(27, 115) <= -beta <= Q(4, 17)
            assert (beta-r).numerator % D == 0 and beta.denominator % 2
            gap = beta - r + D*e
            cleared = gap*beta.denominator*(d-1)
            assert cleared.denominator == 1
            assert 0 < abs(cleared) <= 3*D*d*max(abs(beta.numerator), beta.denominator)
            for k in range(len(T)):
                word = T*2 + T[:k]
                _, dd, _, zz = affine(word)
                digit_gap = (r + D*zz) - r + D*e
                assert digit_gap.numerator % (D*dd) == 0
                assert digit_gap.denominator % 2
                count += 1
    return count


def union(intervals):
    return {i for a, b, _ in intervals for i in range(a, b)}


def minimal_cover(intervals):
    kept = list(intervals)
    full = union(kept)
    for item in intervals:
        kept.remove(item)
        if union(kept) != full:
            kept.append(item)
    assert union(kept) == full
    for i in full:
        assert sum(a <= i < b for a, b, _ in kept) <= 2
    return kept


def parse(w, targets, k, step):
    T = len(w)
    original = union(targets)
    retained = []
    for a, b, p in targets:
        start = a
        for j in range(a, b+1):
            if j < b and w[j] == w[j-p]:
                continue
            q = p*((step+p-1)//p)
            l = start + q-p
            if l < j:
                assert w[l:j] == w[l-q:j-q]
                retained.append((l, j, q))
            start = j+1
    covered = union(retained)
    assert covered <= original
    assert len(original-covered) <= len(targets)*(k+(k+1)*(step-1))
    cuts = {0, T}
    for a, b, _ in retained:
        cuts.update((a, b))
    steps = {p for _, _, p in retained}
    while True:
        new = {c+p for c in cuts for p in steps if c+p <= T}
        if new <= cuts:
            break
        cuts.update(new)
    left = sorted(cuts)
    portions = []
    outer_cuts = set(cuts)
    for i, j in zip(left, left[1:]):
        a, b = i, j
        while a in covered:
            p = next(p for l, r, p in retained if l <= a and b <= r)
            a, b = a-p, b-p
            assert 0 <= a < b and not any(a < c < b for c in cuts)
        assert not (set(range(a, b)) & covered)
        assert w[i:j] == w[a:b]
        portions.append((i, j, a, b))
        outer_cuts.update((a, b))
    used = set()
    complement = set()
    total = 0
    for i, j, a, b in portions:
        inner = sorted(c for c in outer_cuts if a <= c <= b)
        for l, r in zip(inner, inner[1:]):
            word = w[i+l-a:i+r-a]
            total += len(word)
            used.add(word)
            if i not in covered:
                complement.add(word)
    assert total == T
    assert used == complement
    assert sum(map(len, used)) <= T-len(covered)


def coverage_test():
    cases = 0
    for w in words(1, 8):
        T = len(w)
        for k in (0, 1):
            for n in range(1, T+1):
                matches = []
                for j in range(1, T-n+1):
                    for i in range(j):
                        dist = sum(x != y for x, y in zip(w[i:i+n], w[j:j+n]))
                        if dist <= k:
                            matches.append((j, j+n, j-i))
                repeated = len({j for j, _, _ in matches})
                if repeated:
                    assert len(union(matches)) >= n+repeated-1
                if not k:
                    assert T-n+1-repeated == len({w[i:i+n] for i in range(T-n+1)})
                chosen = minimal_cover(matches)
                assert n*len(chosen) <= 2*T
                for step in (1, 2, 3):
                    parse(w, chosen, k, step)
                    cases += 1
    return cases


# Upper rational approximation to log_2(3) via integer powers.
assert 3**100000 < 2**158497
rho = Q(158497, 100000)
lam = 7+10*rho
assert 1+lam/3 < Q(862, 100)
kappa = 13/(13+2*lam)
assert kappa > Q(22146, 100000) and 1-kappa < Q(77854, 100000)
assert 2*(7+5*rho) < 30
print('partial period checks', periodic_test(), 'coverage parsings', coverage_test())
