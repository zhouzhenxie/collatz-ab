"""Enumerate the smallest positive starts for Collatz prefixes made of
OOOOEE and OOOOOEE. O and E denote the input parity of a shortcut step.

Run with Python 3.8+: python3 collatz_blocks.py [maximum_depth]
Runtime grows exponentially in maximum_depth. The default is 20.
"""

import argparse


def smallest_starts(max_depth):
    # For s consecutive odd steps and two even steps the endpoint is
    # (3**s * n + 3**s - 2**s) / 2**(s+2). Each block has one residue.
    blocks = []
    for odd_steps in (4, 5):
        factor = 3**odd_steps
        offset = factor - 2**odd_steps
        modulus = 2**(odd_steps + 2)
        residue = (-offset * pow(factor, -1, modulus)) % modulus
        blocks.append((factor, offset, modulus, residue))

    smallest = [None] * (max_depth + 1)

    def extend(depth, start, period, endpoint, stride):
        # All starts of this prefix are start + period*t. Their endpoints
        # are endpoint + stride*t, where stride is always odd.
        for factor, offset, modulus, residue in blocks:
            lift = ((residue - endpoint) * pow(stride, -1, modulus)) % modulus
            next_start = start + period * lift
            next_depth = depth + 1
            if smallest[next_depth] is None or next_start < smallest[next_depth]:
                smallest[next_depth] = next_start
            if next_depth < max_depth:
                lifted_endpoint = endpoint + stride * lift
                next_endpoint = (factor * lifted_endpoint + offset) // modulus
                extend(next_depth, next_start, period * modulus,
                       next_endpoint, stride * factor)

    extend(0, 0, 1, 0, 1)
    return smallest[1:]


def count_initial_blocks(n, limit):
    """Check a witness by iterating the shortcut map directly."""
    for completed in range(limit):
        odd_steps = 0
        while n % 2:
            n = (3 * n + 1) // 2
            odd_steps += 1
        if odd_steps not in (4, 5) or n % 4:
            return completed
        n //= 4
    return limit


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("maximum_depth", nargs="?", type=int, default=20)
    depth = parser.parse_args().maximum_depth
    if depth < 1:
        parser.error("maximum_depth must be positive")
    print("blocks  smallest_positive_start")
    for r, n in enumerate(smallest_starts(depth), 1):
        assert count_initial_blocks(n, r) == r
        print(f"{r:6d}  {n}")
