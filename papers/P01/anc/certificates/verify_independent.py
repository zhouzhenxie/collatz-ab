"""Independent global B4 verification, using coefficient orders and Abel bounds."""

from fractions import Fraction
from functools import cache
from itertools import combinations, combinations_with_replacement, product


def ordered_patterns(order, support):
    compositions = {}
    for count in range(1, order + 1):
        compositions[count] = [
            tuple(b - a for a, b in zip((0,) + cuts, cuts + (order,)))
            for cuts in combinations(range(1, order), count - 1)
        ]
    for positives in range(1, min(support - 1, order) + 1):
        negatives = support - positives
        if negatives not in compositions:
            continue
        for other_positive_positions in combinations(range(1, support), positives - 1):
            positive_positions = (0,) + other_positive_positions
            for pos_comp in compositions[positives]:
                for neg_comp in compositions[negatives]:
                    pos, neg = iter(pos_comp), iter(neg_comp)
                    yield tuple(next(pos) if j in positive_positions else -next(neg)
                                for j in range(support))


@cache
def envelope(suffix):
    alpha = Fraction(64, 81)
    partial, sums = Fraction(0), []
    for index, coeff in enumerate(suffix):
        partial += coeff * alpha**index
        sums.append(partial)
    denom = 81**(len(suffix) - 1)
    return int(min(sums) * denom), int(max(sums) * denom), denom


@cache
def gap_ratios(gap):
    return [(2**(6 * gap + b), 3**(4 * gap + b)) for b in range(gap + 1)]


def check_pattern(pattern, denominator, max_span):
    visited = 0

    def search(g, t, d, index, span):
        nonlocal visited
        visited += 1
        lower_target = -d - denominator * g
        upper_target = d - denominator * g
        assert lower_target > 0 or upper_target < 0, (pattern, g, d, index)
        if index == len(pattern):
            return
        lo, hi, base = envelope(pattern[index:])
        opposing = -lo if g > 0 else hi
        if opposing <= 0:
            return
        margin = (denominator * abs(g) - d) * base
        gap_limit = None if max_span is None else max_span - span - (len(pattern) - index - 1)
        gap = 1
        while gap_limit is None or gap <= gap_limit:
            ratios = gap_ratios(gap)
            if opposing * denominator * t * ratios[0][0] < margin * ratios[0][1]:
                break
            for num, den in ratios:
                weight = t * num
                if opposing * denominator * weight < margin * den:
                    break
                if denominator * weight * hi < lower_target * den * base:
                    continue
                if denominator * weight * lo > upper_target * den * base:
                    continue
                search(g * den + pattern[index] * weight, weight, d * den,
                       index + 1, span + gap)
            gap += 1

    search(pattern[0], 1, 1, 1, 0)
    return visited


def minimum_residue(length):
    periods = [2**(6 * length + j) for j in range(length + 1)]
    inverses = [pow(3**(4 * length + j), -1, period) for j, period in enumerate(periods)]
    best = None

    def inspect_word(index, additive, denom, b_count):
        nonlocal best
        if index == length:
            x = (-additive * inverses[b_count]) % denom or denom
            best = x if best is None else min(best, x)
            return
        inspect_word(index + 1, 81 * additive + 65 * denom, 64 * denom, b_count)
        inspect_word(index + 1, 243 * additive + 211 * denom, 128 * denom, b_count + 1)

    inspect_word(0, 0, 1, 0)
    assert best is not None
    return best


def final_paths(upper):
    starts = []
    quadruples = 0
    for word in product("AB", repeat=2):
        multiplier, additive, denom = 1, 0, 1
        for letter in word:
            p, c, d = (81, 65, 64) if letter == "A" else (243, 211, 128)
            multiplier, additive, denom = p * multiplier, p * additive + c * denom, d * denom
        low = (-additive * pow(multiplier, -1, denom)) % denom or denom
        high = (upper * denom - additive) // multiplier
        for start in range(low, high + 1, denom):
            x = start
            path = [x]
            for letter in word:
                for odd in [1] * (4 + (letter == "B")) + [0, 0]:
                    assert x % 2 == odd
                    x = (3 * x + 1) // 2 if odd else x // 2
                path.append(x)
            assert x <= upper
            sums = [sum(q) for q in combinations_with_replacement(path, 4)]
            assert len(sums) == len(set(sums)), path
            starts.append(start)
            quadruples += len(sums)
    return sorted(starts), quadruples


def main():
    if not __debug__:
        raise RuntimeError("Run the verifier with Python assertions enabled.")
    span = None
    for denominator, depth in ((10**30, 20), (10**12, 9), (10**7, 5), (10**4, 3)):
        print(f"Q={denominator} prior_span={span}", flush=True)
        for order in (2, 3, 4):
            largest = 2 * order if span is None else min(2 * order, span + 1)
            counts = [sum(check_pattern(p, denominator, span)
                          for p in ordered_patterns(order, k))
                      for k in range(3, largest + 1)]
            print(f"  mass={order} nodes_by_support={counts}", flush=True)
        upper = (64 * 243 * denominator - 65 * 115) // (17 * 115)
        minimum = minimum_residue(depth)
        assert minimum > upper
        print(f"  maximum_endpoint={upper} m_{depth}={minimum}", flush=True)
        span = depth - 1
    starts, quadruples = final_paths(upper)
    assert len(starts) == 21 and quadruples == 315
    print(f"terminal_starts={starts}")
    print(f"eligible_paths={len(starts)} quadruples={quadruples} collisions=0")


if __name__ == "__main__":
    main()
