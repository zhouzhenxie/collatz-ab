"""Independently enumerate coefficient-2 first edges with exact fractions."""

from collections import Counter
from fractions import Fraction

from exact_helpers import MINIMUM_17


def main():
    alpha = Fraction(81, 64)
    beta = Fraction(243, 128)
    inverse = 1 / alpha
    epsilon = Fraction(28, MINIMUM_17)
    coefficients = tuple(c for c in range(-7, 6) if c)
    bins = {}
    for coefficient in coefficients:
        positive = 5 - max(coefficient, 0)
        negative = 7 - max(-coefficient, 0)
        bins[coefficient] = (
            -positive * inverse - epsilon,
            negative * inverse + epsilon,
        )
    maximum_slope = max(
        (high - coefficient) / 2 for coefficient, (_, high) in bins.items()
    )
    cutoff = 1
    while alpha**cutoff <= maximum_slope:
        cutoff += 1
    accepted = Counter()
    for coefficient, (low, high) in bins.items():
        for length in range(1, cutoff):
            for b_count in range(length + 1):
                value = coefficient + 2 * alpha**(length - b_count) * beta**b_count
                if low <= value <= high:
                    accepted[coefficient] += 1
    if cutoff != 6 or sum(accepted.values()) != 55:
        raise SystemExit("unexpected first-edge cutoff or count")
    print(f"maximum examined length={cutoff - 1} exact first edges={sum(accepted.values())}")
    print("by next coefficient:", sorted(accepted.items()))


if __name__ == "__main__":
    main()
