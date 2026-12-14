"""Exact finite checks for shift classes. Python 3, standard library only.

These tests do not establish a threshold for the asymptotic rank theorem.
"""
from fractions import Fraction
from itertools import product

ABC = {"A": (81, 64, 65), "B": (243, 128, 211)}


def parameters(word):
    p, d, t = 1, 1, 0
    for letter in word:
        a, b, c = ABC[letter]
        p, d, t = a * p, b * d, a * t + c * d
    return p, d, t


def witnesses(shifts):
    targets = set(shifts)
    radius = max(map(abs, targets))
    length = 1
    while radius * 64**length >= 81**length:
        length += 1
    hits = []
    for s in sorted(targets):
        x, word = -s, ""
        for _ in range(length - 1):
            options = [(key, (p * x + t) // d)
                       for key, (p, d, t) in ABC.items() if (p * x + t) % d == 0]
            assert len(options) <= 1
            if not options:
                break
            key, x = options[0]
            word += key
            if -x in targets:
                hits.append((s, word, -x))
    return hits


def sample_checks():
    shifts = {-1154, -719, -20, -15, 0, 49, 61}
    bridges = set(witnesses(shifts))
    assert (-719, "AA", -1154) in bridges
    pairs = equal = words = 0
    for size in range(1, 8):
        for w in product("AB", repeat=size):
            words += 1
            w = "".join(w)
            p, d, t = parameters(w)
            x = (-t * pow(p, -1, d)) % d + 10**6 * d
            nodes = []
            y = x
            for j, letter in enumerate(w, 1):
                a, e, c = ABC[letter]
                y, rem = divmod(a * y + c, e)
                assert rem == 0
                p, d, t = parameters(w[:j])
                for s in sorted(shifts):
                    z = Fraction(t + d * s, p)
                    assert Fraction(p, d) * (x + z) == y + s
                    for i, r, u in nodes:
                        if i == j:
                            assert r != s and u != z
                            continue
                        pairs += 1
                        assert (z == u) == ((r, w[i:j], s) in bridges)
                        equal += int(z == u)
                    nodes.append((j, s, z))
    assert equal > 0
    print("words", words, "cross-layer pairs", pairs, "coincidences", equal)


if __name__ == "__main__":
    assert witnesses(range(-19, 61)) == []
    assert witnesses(range(-20, 61)) == [(-15, "A", -20)]
    assert witnesses(range(-19, 62)) == [(33, "B", 61), (49, "A", 61)]
    assert witnesses(range(1000, 1100)) == []
    assert witnesses([0]) == []
    print("maximal interval, both A witnesses and two other sets verified")
    sample_checks()
