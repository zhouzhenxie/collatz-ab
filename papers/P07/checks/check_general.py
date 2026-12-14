"""Finite checks for the ordinary odd-trajectory rank argument.

These test identities, not the asymptotic threshold.
"""
from fractions import Fraction
from itertools import product
from math import prod


def val3(z):
    assert z
    n = 0
    while z % 3 == 0:
        z //= 3
        n += 1
    return n


def path(x, m):
    ys, powers = [x], [1]
    for _ in range(m):
        u = 3*ys[-1]+1
        d = u & -u
        powers.append(d*powers[-1])
        ys.append(u // d)
    return ys, powers


F = (-9, 0, 3, 27)
cnt = pairs = peaks = 0
for x in (*range(1, 1024, 2), (2**100 - 1)//3, 2**127 - 1):
    ys, powers = path(x, 10)
    nodes = []
    c = Fraction(0)
    for j, (y, p) in enumerate(zip(ys, powers)):
        assert p*y <= x*4**j and y <= x*2**j
        if p > 1 and y >= x:
            assert p <= 4**j
            peaks += 1
        if j:
            c += Fraction(powers[j-1], 3**j)
        for shift in F:
            node = c + Fraction(p*shift, 3**j)
            assert node.denominator == 3**j
            assert (x+node)*3**j == p*(y+shift)
            for i, s, other in nodes:
                gap = (node-other)*3**j
                assert gap.denominator == 1
                assert val3(gap.numerator) == (val3(shift-s) if i == j else 0)
                pairs += 1
            nodes.append((j, shift, node))
            cnt += 1

# All short exponent strings, including a large last division.
polys = 0
for es in product((1, 2, 4, 19), repeat=6):
    f, z = 1, [Fraction(0)]
    for j, e in enumerate(es):
        z.append(z[-1] + Fraction(f, 3**(j+1)))
        f <<= e
    for k in (2, 3, 4):
        roots = z[-1-k:-1]
        def order_at(node):
            r = prod(node-a for a in roots)
            return val3(r.numerator)-val3(r.denominator)
        assert order_at(z[0])-order_at(z[-1]) == k*(k+1)//2
        polys += 1
print('Odd nodes, pairs, higher endpoints, interpolation gains',cnt,pairs,peaks,polys)
