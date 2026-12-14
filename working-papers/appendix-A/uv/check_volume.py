"""Check convolution minors independently on small polynomial matrices."""
from fractions import Fraction
from itertools import combinations, product

if not __debug__:
    raise SystemExit('Run Python without -O.')


def logabs(n, p):
    """The trivial logarithmic absolute value for p=0 and -ord_p otherwise."""
    assert n
    def order(z):
        if not p:
            return 0
        r = 0
        while z % p == 0:
            z //= p
            r += 1
        return r
    return order(n.denominator)-order(n.numerator)


def determinant(matrix):
    """Bareiss elimination, integral input."""
    rows = [list(row) for row in matrix]
    previous, sign = 1, 1
    n = len(rows)
    for i in range(n-1):
        if not rows[i][i]:
            j = next((j for j in range(i+1, n) if rows[j][i]), None)
            if j is None:
                return 0
            rows[i], rows[j] = rows[j], rows[i]
            sign = -sign
        pivot = rows[i][i]
        for j in range(i+1, n):
            for k in range(i+1, n):
                u = pivot*rows[j][k]-rows[j][i]*rows[i][k]
                assert u % previous == 0
                rows[j][k] = u//previous
        previous = pivot
    return sign*rows[-1][-1]


def minors(rows, weights, p):
    scores = []
    for cols in combinations(range(len(weights)), len(rows)):
        d = determinant([[row[j] for j in cols] for row in rows])
        if d:
            scores.append(logabs(d, p)+sum(weights[j] for j in cols))
    return max(scores)


def successive_rows(rows, weights, p):
    basis = {}
    total = 0
    for row in rows:
        x = list(row)
        for j, b in basis.items():
            if x[j]:
                x = [u-x[j]*v for u, v in zip(x, b)]
        score, col = max((logabs(u, p)+weights[j], j)
                         for j, u in enumerate(x) if u)
        total += score
        basis[col] = [Fraction(v, x[col]) for v in x]
    return total


def expand(K, T, cut, beta, tau):
    width = T+max(len(poly) for row in K for poly in row)
    weights = [b+l*tau for b in beta for l in range(width)]
    rows, cost = [], 0
    for r, d in zip(K, cut):
        for s in range(T-d+1):
            row = [0]*len(weights)
            for i, poly in enumerate(r):
                for j, coeff in enumerate(poly):
                    row[i*width+s+j] = coeff
            rows.append(row)
            cost += s*tau
    return rows, weights, cost


def gauss(f, tau, p):
    return max(logabs(c, p)+i*tau for i, c in enumerate(f) if c)


def sample_projection():
    K = [[[1,2],[2,-3],[1,0]], [[-2,3],[3,1],[0,1]]]
    total = 0
    for p, tau, T in product((0,2,3), (-2,0,2), (1,2)):
        beta = (2,-1,3)
        def score(cols):
            i, j = cols
            f = [0]*3
            for a, b in product(range(2), repeat=2):
                f[a+b] += K[0][i][a]*K[1][j][b]-K[0][j][a]*K[1][i][b]
            return gauss(f, tau, p)+beta[i]+beta[j]
        cols = max(combinations(range(3), 2), key=score)
        selected = [[row[j] for j in cols] for row in K]
        rows, w, _ = expand(K, T, (0,1), beta, tau)
        sub, v, _ = expand(selected, T, (0,1), [beta[j] for j in cols], tau)
        assert minors(rows, w, p) == minors(sub, v, p) == successive_rows(rows, w, p)
        total += 1
    return total


def sample_shear():
    # Matrix h(t) times the shear e_1 -> e_1+6t^2 e_2.
    # Exactly max(0,2+d_2-d_1) of the added monomials cross the boundary.
    h = [2,3,6]
    K = [[h,[0,0,12,18,36]], [[0],h]]
    total = 0
    for p, tau, cut, T in product((0,2,3), (-1,0,2),
                                  ((0,0),(1,0),(0,2),(3,0)), (5,15)):
        beta = (1,3)
        rows, w, initial = expand(K, T, cut, beta, tau)
        excess = max(0, 2+cut[1]-cut[0])
        charge = max(0, logabs(6,p)+2*tau+beta[1]-beta[0])
        expected = sum((T+1-d)*(b+gauss(h, tau, p)) for b,d in zip(beta,cut))
        assert successive_rows(rows, w, p)-initial == expected+excess*charge
        total += 1
    return total


if __name__ == '__main__':
    print('Convolution, exhaustive minor and projection tests:', sample_projection())
    print('Convolution, exact boundary corrections for shears:', sample_shear())
