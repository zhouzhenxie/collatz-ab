"""Exact finite checks of shortcut-window arithmetic for the Syracuse extension."""
from fractions import Fraction
from itertools import product
from math import gcd

if not __debug__:
    raise SystemExit("Use Python with assertions enabled.")


def affine(bits):
    P, D, t = 1, 1, 0
    for odd in bits:
        if odd:
            P, t = 3*P, 3*t+D
        D *= 2
    assert 0 <= t <= 3**len(bits)-2**len(bits)
    return P, D, t


def check(bits):
    P, D, t = affine(bits)
    start = 2**2048 + (-t*pow(P, -1, D)) % D
    states, odd, normalized = [start], [], []
    for i, bit in enumerate(bits):
        x = states[-1]
        assert x & 1 == bit
        if bit:
            odd.append(i)
        states.append((3*x+1)//2 if bit else x//2)
    if states[-1] % 2:
        odd.append(len(bits))
    for i, x in enumerate(states):
        a, b, c = affine(bits[:i])
        assert b*x == a*start+c and start <= x*2**i <= start*4**i
        normalized.append(Fraction(x*b, a))
        assert 0 <= normalized[-1]-start <= 2**i
    pairs = 0
    for i in odd:
        for j in odd:
            if j <= i:
                continue
            pairs += 1
            a, b, c = affine(bits[i:j])
            y, x = states[j], states[i]
            assert b*y-a*x == c and 0 < gcd(x, y) <= c <= 3**(j-i)
            ratio = normalized[j]/normalized[i]
            assert 1 < ratio == 1 + Fraction(c, a*x)
            assert ratio-1 < Fraction(1, 2**2000)
    return pairs


def shift_obstruction():
    # The fixed-point error +1 persists. This checks why the general orbit
    # statement counts exact powers only.
    K = 4000
    x = 2**K+1
    for j in range(14):
        assert x-1 == 2**(K-2*j)*3**j
        if not j % 2:
            assert x-1 == (2**(K//2-j)*3**(j//2))**2
        assert x % 2 and (3*x+1) % 8 == 4
        x = (3*x+1)//4


if __name__ == '__main__':
    totals = [check(bits) for n in range(1, 10)
              for bits in product((0, 1), repeat=n)]
    print(len(totals), 'parity words and', sum(totals), 'odd pairs verified.')
    shift_obstruction()
    print('The constant +1 error example also checks.')
