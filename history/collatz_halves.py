"""Exact minimum positive start for r Collatz blocks, by splitting a word.

A = OOOOEE, B = OOOOOEE for the shortcut map. The input parity is
recorded at each step. The endpoint after the last E may have either parity.
Run: python3 collatz_halves.py 24 25 32
"""

import argparse
from bisect import bisect_left
from time import monotonic


def half_groups(length):
    """Group (least residue, endpoint at that residue) by the number of Bs."""
    result = [[] for _ in range(length + 1)]
    powers = {}
    for b in range(length + 1):
        modulus = 1 << (6 * length + b)
        numerator = 3 ** (4 * length + b)
        powers[b] = (modulus, numerator, pow(numerator, -1, modulus))

    def visit(depth, b, offset, denominator):
        if depth == length:
            modulus, numerator, inverse = powers[b]
            start = (-offset * inverse) % modulus
            endpoint = (numerator * start + offset) // modulus
            result[b].append((start, endpoint))
            return
        visit(depth + 1, b, 81 * offset + 65 * denominator, denominator * 64)
        visit(depth + 1, b + 1, 243 * offset + 211 * denominator, denominator * 128)

    visit(0, 0, 0, 1)
    return result


def minimum_start(length):
    if length < 1:
        raise ValueError("length must be positive")
    first_length = (length + 1) // 2
    second_length = length - first_length
    first = half_groups(first_length)
    second = first if first_length == second_length else half_groups(second_length)
    if second_length == 0:
        return min(row[0] for group in first for row in group)

    best = None
    for left_b, prefixes in enumerate(first):
        period = 1 << (6 * first_length + left_b)
        stride = 3 ** (4 * first_length + left_b)
        for right_b, suffixes in enumerate(second):
            modulus = 1 << (6 * second_length + right_b)
            mask = modulus - 1
            inverse = pow(stride, -1, modulus)
            targets = sorted((b * inverse) & mask for b, _ in suffixes)
            for a, endpoint in prefixes:
                base = (endpoint * inverse) & mask
                idx = bisect_left(targets, base)
                nearest = targets[idx] if idx < len(targets) else targets[0] + modulus
                candidate = a + period * (nearest - base)
                if best is None or candidate < best:
                    best = candidate
    return best


def verify_witness(start, length):
    """Independently decode by ordinary shortcut steps without residue tests."""
    n = start
    letters = []
    for _ in range(length):
        odd_steps = 0
        while n % 2:
            n = (3 * n + 1) // 2
            odd_steps += 1
        assert odd_steps in (4, 5) and n % 4 == 0
        letters.append("A" if odd_steps == 4 else "B")
        n //= 4
    return "".join(letters), n


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lengths", nargs="+", type=int)
    for length in parser.parse_args().lengths:
        t0 = monotonic()
        start = minimum_start(length)
        word, endpoint = verify_witness(start, length)
        print(length, start, word, "endpoint", endpoint, f"{monotonic()-t0:.3f}s", flush=True)
