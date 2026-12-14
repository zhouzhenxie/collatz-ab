"""Independent integer arithmetic check of the sparse seven-term certificate."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction


MIN_START = 22265218824390426280160580303
SCALE = 81 * MIN_START
MASS_UNIT = 64 * MIN_START
TOLERANCE = 81 * 28
TABLE_LENGTH = 96


def slope_table():
    values = []
    powers3 = [3 ** j for j in range(5 * TABLE_LENGTH + 1)]
    for length in range(1, TABLE_LENGTH + 1):
        for count_b in range(length + 1):
            power = powers3[4 * length + count_b]
            shift = 6 * length + count_b
            values.append((power, shift, length))
    values.sort(key=lambda row: Fraction(row[0], 1 << row[1]))
    return values


def cut(values, denominator, target, strict):
    """First slope greater than target/denominator, or at least that ratio."""
    a, b = 0, len(values)
    while a < b:
        mid = (a + b) // 2
        power, shift, _ = values[mid]
        left, right = power * denominator, target << shift
        if left < right or (strict and left == right):
            a = mid + 1
        else:
            b = mid
    return a


def replay(max_support):
    slopes = slope_table()
    omitted_power = 81 ** (TABLE_LENGTH + 1)
    omitted_shift = 6 * (TABLE_LENGTH + 1)
    checked = Counter()
    terminals = Counter()

    def search(num, bits, pos, neg, depth, span):
        checked[depth] += 1
        if not (pos or neg):
            assert abs(num) * MIN_START <= 28 << bits
            terminals[depth] += 1
            assert span < 17
            return

        slots = max_support - depth
        if slots == 0 or (pos > 0) + (neg > 0) > slots:
            return
        coefficients = (pos or -neg,) if slots == 1 else range(-neg, pos + 1)
        denominator = abs(num) * SCALE

        for coefficient in coefficients:
            if not coefficient:
                continue
            next_pos = pos - max(coefficient, 0)
            next_neg = neg - max(-coefficient, 0)
            if (next_pos > 0) + (next_neg > 0) > slots - 1:
                continue
            low = -next_pos * MASS_UNIT - TOLERANCE - coefficient * SCALE
            high = next_neg * MASS_UNIT + TOLERANCE - coefficient * SCALE
            if num < 0:
                low, high = -high, -low
            low, high = low << bits, high << bits
            if high <= denominator:
                continue
            assert omitted_power * denominator > high << omitted_shift
            left = cut(slopes, denominator, low, False)
            right = cut(slopes, denominator, high, True)
            for power, shift, length in slopes[left:right]:
                next_bits = bits + shift
                next_num = num * power + (coefficient << next_bits)
                assert next_num
                search(next_num, next_bits, next_pos, next_neg, depth + 1, span + length)

    search(1, 0, 6, 7, 1, 0)
    print("support", max_support)
    print("visited", [checked[j] for j in range(1, max_support + 1)])
    print("terminals", [terminals[j] for j in range(1, max_support + 1)])


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--support", default=5, type=int, choices=range(2, 15))
    replay(parser.parse_args().support)
