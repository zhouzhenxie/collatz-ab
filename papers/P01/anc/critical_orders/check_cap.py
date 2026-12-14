"""Independently realize the four thresholds on positive integer parity paths."""

BRANCHES = {"A": (81, 65, 64), "B": (243, 211, 128)}


def realize(word):
    p, t, d = 1, 0, 1
    for letter in word:
        a, b, c = BRANCHES[letter]
        p, t, d = a * p, a * t + b * d, c * d
    start = (-t * pow(p, -1, d)) % d + 100 * d
    values = [start]
    for letter in word:
        n = values[-1]
        for parity in "O" * (4 if letter == "A" else 5) + "EE":
            assert (n % 2 == 1) == (parity == "O")
            n = (3 * n + 1) // 2 if n % 2 else n // 2
        assert n > values[-1]
        values.append(n)
    return values


def check(q, cap, prefix, tail, extra):
    main = 115 * abs(q) + sum(prefix) + tail
    word = "A" * main + "A" + "A" * len(prefix) + "B" * (17 * abs(q)) + "A" * tail
    flow = [-1] * main + [0] + prefix + [1] * (17 * abs(q) + tail)
    if q < 0:
        flow = [-k for k in flow]
    coeffs = [0] * (len(word) + 1)
    for i, (letter, k) in enumerate(zip(word, flow, strict=True)):
        p, _, d = BRANCHES[letter]
        coeffs[i] += p * k
        coeffs[i + 1] -= d * k
    original = len(coeffs)
    padding = 7
    xs = realize(word + "B" * padding)
    left = [max(0, v) for v in coeffs] + [1] * padding
    right = [max(0, -v) for v in coeffs] + [1] * padding
    expected = 1955 * abs(q) + 192 + extra
    assert sum(left) == sum(right) == expected + padding
    assert len(xs) == len(left) == len(right) == original + padding
    assert max(left + right) <= cap
    assert sum((a - b) * x for a, b, x in zip(left, right, xs, strict=True)) == 3888 * q
    return max(left + right), expected


if __name__ == "__main__":
    for cap, prefix, tail, extra in [
        (115, [1, 2], 1, 51), (127, [1, 2], 1, 51),
        (128, [1, 2], 0, 51), (161, [1, 2], 0, 51),
        (162, [2], 0, 34), (178, [2], 0, 34),
        (179, [1], 0, 17), (242, [1], 0, 17), (243, [], 0, 0),
    ]:
        print(cap, [check(q, cap, prefix, tail, extra) for q in (1, -1, 2, -2, 7)])
