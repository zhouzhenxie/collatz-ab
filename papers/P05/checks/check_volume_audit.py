"""Independent exact minor enumeration for the polynomial convolution lemma.

All logarithms and weights use the same scale. We use -2*v_p on Q, or
zero on nonzero elements in characteristic five and in the trivial case.
No matrix library and no floating-point arithmetic are used.
"""
from itertools import combinations, product

if not __debug__:
    raise SystemExit("Enable assertions.")


def determinant(A):
    """Bareiss elimination on the integer representatives of the entries."""
    if not A:
        return 1
    sign, last = 1, 1
    for i in range(len(A)-1):
        j = next((j for j in range(i, len(A)) if A[j][i]), None)
        if j is None:
            return 0
        if i != j:
            A[i], A[j] = A[j], A[i]
            sign *= -1
        pivot = A[i][i]
        for j in range(i+1, len(A)):
            for k in range(i+1, len(A)):
                num = A[j][k]*pivot - A[j][i]*A[i][k]
                assert num % last == 0
                A[j][k] = num // last
        last = pivot
    return sign*A[-1][-1]


def rho(a, p):
    if p == 5:
        a %= 5
    if not a:
        return None
    r = 0
    if p in (2, 3):
        while a % p == 0:
            r -= 2
            a //= p
    return r


def gauss(f, p, tau):
    return max(r+i*tau for i, a in enumerate(f)
               if (r := rho(a, p)) is not None)


def mul(f, g):
    h = [0]*(len(f)+len(g)-1)
    for i, a in enumerate(f):
        for j, b in enumerate(g):
            h[i+j] += a*b
    return tuple(h)


def add(f, g):
    h = [0]*max(len(f), len(g))
    for a in (f, g):
        for i, v in enumerate(a):
            h[i] += v
    return tuple(h)


def volume(K, d, beta, T, p, tau):
    """Retain every output degree. Evaluate all square minors directly."""
    rows = [(a, s) for a in range(len(K)) for s in range(T-d[a]+1)]
    W = sum(s*tau for a, s in rows)
    cols = []
    weights = []
    for j, b in enumerate(beta):
        for l in range(max(s+len(K[a][j]) for a, s in rows)):
            col = [K[a][j][l-s] if 0 <= l-s < len(K[a][j]) else 0
                   for a, s in rows]
            if any(col):
                cols.append(col)
                weights.append(b+l*tau)
    best = None
    for J in combinations(range(len(cols)), len(rows)):
        v = rho(determinant([cols[j][:] for j in J]), p)
        if v is not None:
            r = v+sum(weights[j] for j in J)-W
            best = r if best is None else max(best, r)
    assert best is not None
    return best


def main():
    # K is the product of a shear and a diagonal matrix B, extended by
    # a column equal to the sum of the first two original columns.
    # The phrase "original columns" here refers to the product S*B.
    f, g, h = (2, 1), (1, 2), (4, 1)
    fh = mul(f, h)
    I, O = (1,), (0,)
    S = ((I, f), (O, I))
    B = ((g, O), (O, h))
    A = ((g, fh), (O, h))
    K = ((g, fh, add(g, fh)), (O, h, h))
    cases = 0
    for p, tau, T in product((0, 2, 3, 5), (-3, 0, 2), (1, 2)):
        # K=(t), d=0 would lose the last row under an output cutoff T.
        assert volume((((0, 1),),), (0,), (1,), T, p, tau) == (T+1)*(tau+1)
        rf, rg, rh = (gauss(a, p, tau) for a in (f, g, h))
        assert gauss(mul(g, h), p, tau) == rg+rh
        assert gauss(fh, p, tau) == rf+rh
        zero = (0, 0)
        vs = volume(S, zero, zero, T, p, tau)
        vb = volume(B, zero, zero, T, p, tau)
        va = volume(A, zero, zero, T, p, tau)
        assert abs(vs) <= max(0, rf)
        assert vb == (T+1)*(rg+rh)
        assert abs(va-vs-vb) <= 4*max(abs(rg), abs(rh))
        for b1, b2 in [(-1, 3), (2, 2)]:
            b3 = min(b1, b2)
            # Right inverse for K uses A^{-1} above a zero last row.
            C = max(0, rg+b1, rf+rh+b2, rh+b2,
                    -rg-b1, rf-rg-b1, -rh-b2)
            full = volume(A, zero, (b1, b2), T, p, tau)
            assert abs(full-va-(T+1)*(b1+b2)) <= 2*2*abs(b1-b2)
            for d in ((0, 0), (0, 1), (1, 0)):
                value = volume(K, d, (b1, b2, b3), T, p, tau)
                assert value == volume(A, d, (b1, b2), T, p, tau)
                assert abs(value-full) <= sum(d)*C
                cases += 1
    print("volume OK,", cases, "weighted cases with direct maximal-minor enumeration")


if __name__ == "__main__":
    main()
