"""Compare template matches with direct evaluation of ordered word tuples."""

from fractions import Fraction as F
from itertools import product

from affine_templates import affine_records


def values_at(start, maps, gaps):
    x, values = F(start), [F(start)]
    for word in gaps:
        for letter in word:
            a, b = maps[letter]
            x = a * x + b
        values.append(x)
    return values


def observed_affine(coeffs, at_zero, at_one):
    # Independently evaluate the observable at 0 and 1 to recover K and G.
    zero = sum(c * x for c, x in zip(coeffs, at_zero))
    one = sum(c * x for c, x in zip(coeffs, at_one))
    return one - zero, zero


def check_suite(maps, lists, bounds):
    words = [w for length in (1, 2) for w in product(maps, repeat=length)]
    samples = {}
    checked, witnesses = 0, 0
    for coeffs in lists:
        size = len(coeffs)
        if size not in samples:
            samples[size] = [(g, values_at(0, maps, g), values_at(1, maps, g))
                             for g in product(words, repeat=size - 1)]
        for bound in bounds:
            records = affine_records(maps, coeffs, bound)
            for gaps, at_zero, at_one in samples[size]:
                g, k = observed_affine(coeffs, at_zero, at_one)
                matches = [(r.slope, r.constant) for r in records if r.matches(gaps, maps)]
                expected = [(g, k)] if abs(g) <= bound else []
                assert matches == expected, (coeffs, gaps, bound, matches, expected)
                checked += 1
            # Include witnesses even when a fixed slot exceeds the brute word bound.
            for record in records:
                gaps = tuple(tuple(maps) * (j + 1) if slot is None else slot
                             for j, slot in enumerate(record.slots))
                assert record.matches(gaps, maps)
                affine = observed_affine(coeffs, values_at(0, maps, gaps), values_at(1, maps, gaps))
                assert affine == (record.slope, record.constant)
                witnesses += 1
    return checked, witnesses


def check_examples():
    maps = {"u": (2, 1), "v": (2, 3)}
    coeffs = (-2, 1, 2, -1)
    records = affine_records(maps, coeffs)
    constants = {r.slots: r.constant for r in records}
    assert constants == {
        (("u",), None, ("u",)): 0, (("u",), None, ("v",)): -2,
        (("v",), None, ("u",)): 2, (("v",), None, ("v",)): 0,
    }
    first = next(r for r in records if r.slots == (("u",), None, ("u",)))
    assert first.matches((("u",), ("v", "u") * 20, ("u",)), maps)
    assert not first.matches((("u",), (), ("u",)), maps)
    assert not first.matches((("u",), ("foreign",), ("u",)), maps)
    assert not first.matches((("u",), ("u",)), maps)
    ordered = {r.slots: r.constant for r in affine_records(maps, (-4, 1))}
    assert ordered == {
        (("u", "u"),): 3, (("u", "v"),): 5, (("v", "u"),): 7, (("v", "v"),): 9,
    }
    # Distinct free connectors may be varied independently.
    more = affine_records(maps, (-2, 1, -2, 1, 4, -2))
    template = next(r for r in more if r.slots == (("u",), None, ("u",), None, ("u",)))
    assert template.constant == 0
    for gap1, gap2 in product((("u",), ("v", "u") * 8), repeat=2):
        gaps = (("u",), gap1, ("u",), gap2, ("u",))
        assert template.matches(gaps, maps)
        assert observed_affine((-2, 1, -2, 1, 4, -2),
                               values_at(0, maps, gaps), values_at(1, maps, gaps)) == (0, 0)


def main():
    if not __debug__:
        raise RuntimeError("Run this check with assertions enabled.")
    check_examples()
    integer_lists = [c for length in range(1, 4)
                     for c in product((-2, -1, 1, 2), repeat=length)]
    integer_lists.extend(product((-1, 1), repeat=4))
    rational_lists = [(F(-3, 2), F(1)), (F(-5, 2), F(1)),
                      (F(-1, 2), F(3, 2)), (F(-1), F(1), F(-1, 2))]
    suites = [
        ({"u": (2, 1), "v": (2, 3)}, integer_lists, (F(0), F(1))),
        ({"p": (F(3, 2), F(-1, 3)), "q": (F(5, 3), F(7, 5))},
         rational_lists, (F(0), F(1, 2))),
    ]
    checked, witnesses = 0, 0
    for maps, lists, bounds in suites:
        n, w = check_suite(maps, lists, bounds)
        checked += n
        witnesses += w
    print(f"{checked} direct word-tuple comparisons; {witnesses} template witnesses; all passed.")


if __name__ == "__main__":
    main()
