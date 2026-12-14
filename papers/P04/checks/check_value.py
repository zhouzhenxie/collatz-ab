"""Exact constant comparisons for the one-variable lemma in value.tex."""
from fractions import Fraction as Q


def require(condition, name):
    if not condition:
        raise ArithmeticError(name)


def logarithms():
    # 2*atanh(1/3) = ln 2. A strict lower bound uses two positive terms.
    require(2 * (Q(1, 3) + Q(1, 81)) > Q(2, 3), "base conversion")
    # exp(3)>11 gives 1+ln(10N+1)<4+ln N for N>=1.
    require(1 + 3 + Q(9, 2) + Q(27, 6) > 11, "exponent bound")
    lo, hi = Q(19, 12), Q(317, 200)
    require(2**19 < 3**12 and 3**200 < 2**317, "log2(3)")
    for a, b in [(6, 4), (7, 5)]:
        require(b * lo - a >= Q(1, 3), "lower growth")
        require(b * hi - a <= min(Q(925, 1000), Q(a, 7)), "upper growth")
    require(3**9 < 141**2, "Matveev power of three")
    coeff = 24 * Q(7, 5) * 30**6 * 141
    # Normalise d(1+d(d-1)/2+(d-1)J) by d^4 J L^2, with d,J,L>=1.
    other = 1 + Q(1, 2) + 1
    require(other + 3 <= 8, "other roots and exceptional-root overhead")
    require(coeff + 8 < 2**42, "polynomial constant")
    return hi, coeff


if __name__ == "__main__":
    _, leading = logarithms()
    print(f"Polynomial coefficient including slack: {leading + 8} < 2^42.")
