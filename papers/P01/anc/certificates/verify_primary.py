"""Global B4 verification by signed mass bounds and incremental cylinder lifting."""

from fractions import Fraction
from functools import lru_cache
from itertools import combinations_with_replacement


@lru_cache(maxsize=None)
def power_three(exponent):
    return 3**exponent


def feasible(positive, negative, slots):
    return int(positive > 0) + int(negative > 0) <= slots <= positive + negative


def verify_separation(order, distinct, denominator, max_span):
    # Partial slope sum g/3^s, last used slope weight 2^k/3^s.
    nodes = 0

    def visit(g, k, s, positive, negative, slots, span):
        nonlocal nodes
        nodes += 1
        margin = abs(g) * denominator - power_three(s)
        assert margin > 0, (g, k, s, positive, negative, slots, span)
        if slots == 0:
            return
        opposing = negative if g > 0 else positive
        if opposing == 0:
            return
        gap = 1
        while max_span is None or span + gap + slots - 1 <= max_span:
            new_bit = 1 << (k + 6 * gap)
            gap_denom = power_three(4 * gap)
            if opposing * denominator * new_bit < margin * gap_denom:
                break
            for b_count in range(gap + 1):
                if opposing * denominator * new_bit < margin * gap_denom:
                    break
                common = g * gap_denom
                for coeff in range(-negative, positive + 1):
                    if coeff == 0:
                        continue
                    next_positive = positive - max(0, coeff)
                    next_negative = negative - max(0, -coeff)
                    if feasible(next_positive, next_negative, slots - 1):
                        visit(common + coeff * new_bit, k + 6 * gap + b_count,
                              s + 4 * gap + b_count, next_positive,
                              next_negative, slots - 1, span + gap)
                new_bit *= 2
                gap_denom *= 3
            gap += 1

    for first in range(1, order + 1):
        if feasible(order - first, order, distinct - 1):
            visit(first, 0, 0, order - first, order, distinct - 1, 0)
    return nodes


def minimum_start(depth):
    minimum = None
    blocks = ((81, 65, 64, 15), (243, 211, 128, 95))

    def visit(start, modulus, endpoint, stride, remaining):
        nonlocal minimum
        if remaining == 0:
            if minimum is None or start < minimum:
                minimum = start
            return
        for factor, offset, period, residue in blocks:
            lift = (residue - endpoint) * pow(stride, -1, period) % period
            first = start + modulus * lift
            if minimum is not None and first >= minimum:
                continue
            seed = endpoint + stride * lift
            visit(first, modulus * period, (factor * seed + offset) // period,
                  stride * factor, remaining - 1)

    visit(0, 1, 0, 1, depth)
    assert minimum is not None
    return minimum


def final_search(upper):
    eligible = []
    quadruples = 0
    for start in range(1, upper + 1):
        path = [start]
        x = start
        while True:
            if x % 64 == 15:
                x = (81 * x + 65) // 64
            elif x % 128 == 95:
                x = (243 * x + 211) // 128
            else:
                break
            if x > upper:
                break
            # Record the terminal even when it has no succeeding block.
            path.append(x)
        if len(path) < 3:
            continue
        eligible.append(start)
        sums = [sum(terms) for terms in combinations_with_replacement(path, 4)]
        assert len(sums) == len(set(sums)), path
        quadruples += len(sums)
    return eligible, quadruples


def main():
    if not __debug__:
        raise RuntimeError("Run the verifier with Python assertions enabled.")
    span = None
    constant = Fraction(243, 115)
    for denominator, depth in ((10**30, 20), (10**12, 9), (10**7, 5), (10**4, 3)):
        print(f"Q={denominator} prior_span={span}", flush=True)
        for order in (2, 3, 4):
            largest = 2 * order if span is None else min(2 * order, span + 1)
            counts = [verify_separation(order, distinct, denominator, span)
                      for distinct in range(3, largest + 1)]
            print(f"  mass={order} nodes_by_support={counts}", flush=True)
        upper = int((64 * constant * denominator - 65) / 17)
        minimum = minimum_start(depth)
        assert minimum > upper
        print(f"  maximum_endpoint={upper} m_{depth}={minimum}", flush=True)
        span = depth - 1
    starts, quadruples = final_search(upper)
    assert len(starts) == 21 and quadruples == 315
    print(f"terminal_starts={starts}")
    print(f"eligible_paths={len(starts)} quadruples={quadruples} collisions=0")


if __name__ == "__main__":
    main()
