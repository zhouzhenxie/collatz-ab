"""Enumerate coefficient words using position-dependent inverse-slope bounds."""

from fractions import Fraction
from functools import cache
from itertools import combinations, product
from argparse import ArgumentParser

ALPHA = Fraction(81, 64)
Q = 1 / ALPHA
EPSILON = Fraction(28, 22265218824390426280160580303)


@cache
def compositions(total, parts):
    if not parts:
        return ((),) if total == 0 else ()
    return tuple((a,) + rest for a in range(1, total + 2 - parts)
                 for rest in compositions(total - a, parts - 1))


def coefficient_words(size):
    for number_positive in range(1, size - 1):
        for positive_positions in combinations(range(size - 1), number_positive):
            positive = set(positive_positions)
            for p, n in product(compositions(6, number_positive),
                                compositions(7, size - 1 - number_positive)):
                p = iter(p)
                n = iter(n)
                yield tuple(next(p) if j in positive else -next(n)
                            for j in range(size - 1)) + (1,)


@cache
def gap_slopes(length):
    return tuple(ALPHA ** length * Fraction(3, 2) ** b
                 for b in range(length + 1))


def check_size(size):
    examined = [0] * size
    for c in coefficient_words(size):
        limits = [(sum(max(c[i], 0) * Q ** (j - i) for i in range(j)),
                   sum(max(-c[i], 0) * Q ** (j - i) for i in range(j)))
                  for j in range(size)]

        def search(j, current, span):
            examined[size - j - 1] += 1
            if j == 0:
                if abs(current) <= EPSILON and span >= 17:
                    raise AssertionError((c, current, span))
                return
            assert current
            p, n = limits[j - 1]
            low = (-p - EPSILON - c[j - 1]) / current
            high = (n + EPSILON - c[j - 1]) / current
            if low > high:
                low, high = high, low
            length = 1
            while gap_slopes(length)[0] <= high:
                for ratio in gap_slopes(length):
                    if ratio > high:
                        break
                    if ratio >= low:
                        search(j - 1, c[j - 1] + ratio * current, span + length)
                length += 1

        search(size - 1, Fraction(1), 0)
    print(f"support={size} checked={examined} terminals=0", flush=True)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--maximum", type=int, default=5)
    args = parser.parse_args()
    for length in range(3, args.maximum + 1):
        check_size(length)
