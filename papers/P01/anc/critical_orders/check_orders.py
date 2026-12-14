"""Construct exact positive Collatz witnesses and test the net-count formula."""

from functools import lru_cache
from itertools import product
from math import gcd, lcm


BLOCK = {"A": (81, 64, 65, "111100"), "B": (243, 128, 211, "1111100")}


def legal_start(word):
    """Return the least positive input and period by lifting one block at a time."""
    start, endpoint, period, numerator = 1, 1, 1, 1
    for letter in word:
        p, d, t, _ = BLOCK[letter]
        lift = (-(p * endpoint + t) * pow(p * numerator, -1, d)) % d
        start += period * lift
        endpoint = (p * (endpoint + numerator * lift) + t) // d
        period *= d
        numerator *= p
    return start, period


def step_by_parity(start, word):
    boundaries = [start]
    for letter in word:
        p, d, t, bits = BLOCK[letter]
        x = boundaries[-1]
        for step in bits:
            assert x % 2 == int(step)
            x = (3 * x + 1) // 2 if x % 2 else x // 2
        assert d * x == p * boundaries[-1] + t
        boundaries.append(x)
    return boundaries


def check_flow(word, flow, order, difference):
    coefficients = [0] * (len(word) + 1)
    for i, (letter, k) in enumerate(zip(word, flow)):
        p, d, _, _ = BLOCK[letter]
        coefficients[i] += p * k
        coefficients[i + 1] -= d * k
    assert len(word) == len(flow)
    assert sum(coefficients) == 0
    assert sum(max(c, 0) for c in coefficients) == order
    start, period = legal_start(word)
    for lift in (0, 1, 17):
        xs = step_by_parity(start + period * lift, word)
        assert sum(c * x for c, x in zip(coefficients, xs)) == difference
    print(f"length={len(word):3d} order={order:4d} difference={difference:6d} "
          f"least_start_bits={start.bit_length()} lifts=0,1,17")
    return start


def minimum_mass(branches, net):
    """Proposition on prescribed net counts. Work on the unrestricted alphabet."""
    assert len(branches) == len(net) and any(net)
    growth = tuple(p - d for p, d in branches)
    pos = tuple(max(n, 0) for n in net)
    neg = tuple(max(-n, 0) for n in net)
    weight = sum(a * z for a, z in zip(growth, pos))
    assert weight == sum(a * z for a, z in zip(growth, neg))
    d_min = min(d for _, d in branches)
    cap = max(d for (_, d), n in zip(branches, pos) if n)
    cap += max(d for (_, d), n in zip(branches, neg) if n) - 2 * d_min

    @lru_cache(None)
    def cost(left, incoming):
        if not any(left):
            return incoming
        choices = []
        for i, (p, d) in enumerate(branches):
            for k in range(1, left[i] + 1):
                rest = list(left)
                rest[i] -= k
                choices.append(max(incoming - p * k, 0) + cost(tuple(rest), d * k))
        return min(choices)

    best = None
    for extra in product(*(range(cap // a + 1) for a in growth)):
        excess = sum(a * w for a, w in zip(growth, extra))
        if excess > cap:
            continue
        positive_cost = cost(tuple(x + w for x, w in zip(pos, extra)), 0)
        negative_cost = cost(tuple(x + w for x, w in zip(neg, extra)), 0)
        mass = weight + excess + positive_cost + negative_cost
        best = mass if best is None else min(best, mass)
    return best


def main():
    assert check_flow("AA", [1, -1], 145, 0) == 719
    check_flow("AAA", [1, 0, -1], 145, 0)
    for q in (1, 2, 3):
        first, second = 115 * q, 17 * q
        check_flow("A" * first + "B" * second, [1] * first + [-1] * second,
                   1955 * q + 192, -3888 * q)
    assert step_by_parity(479, "BA") == [479, 911, 1154]
    assert 9 * 479 + 16 * 1154 == 25 * 911 == 22775

    tests = 0
    for d1, d2, a1, a2 in product(range(1, 5), repeat=4):
        p1, p2 = d1 + a1, d2 + a2
        if gcd(p1 * p2, d1 * d2) != 1:
            continue
        g = gcd(a1, a2)
        for q in (1, 2, -1):
            result = minimum_mass(((p1, d1), (p2, d2)), (q * a2 // g, -q * a1 // g))
            assert result == lcm(a1, a2) * abs(q) + d1 + d2
            tests += 1
    print(f"two-type formula against general recurrence: {tests} checks")
    assert minimum_mass(((101, 100), (103, 100)), (3, -1)) == 203
    # The lower bound is 105 when type 3 occurs, by the cost of one paired
    # occurrence. Verify the upper bound directly from the exhibited word.
    branches = ((101, 100), (103, 100), (101, 1))
    choices = (0, 0, 0, 2, 1, 2)
    flow = (1, 1, 1, 1, -1, -1)
    coefficients = [0] * (len(flow) + 1)
    net = [0] * len(branches)
    for i, (s, k) in enumerate(zip(choices, flow)):
        p, d = branches[s]
        coefficients[i] += p * k
        coefficients[i + 1] -= d * k
        net[s] += k
    assert net == [3, -1, 0]
    assert sum(coefficients) == 0 and sum(max(c, 0) for c in coefficients) == 105
    print("all critical-order, finite-word, and neutral-type witnesses verified")


if __name__ == "__main__":
    main()
