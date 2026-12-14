"""Exact tests for the commuting-word step of uvwords.tex."""
from fractions import Fraction as Q
from itertools import product

if not __debug__:
    raise RuntimeError("Run without -O to keep arithmetic assertions.")


def phase(word):
    p = d = 1
    t = z = 0
    for letter in word:
        a, b, c = (81, 64, 4) if letter == 'A' else (243, 128, 27)
        t = a*t + d*c
        z += d*(5*b//64)
        p *= a
        d *= b
    return Q(t, p-d), Q(z, d-1)


def check():
    words = [''.join(w) for l in range(1, 8) for w in product('AB', repeat=l)]
    pairs = runs = 0
    for T in words:
        table = [X for X in words if X+T == T+X]
        pairs += len(table)
        for X in table:
            for Y in table:
                U = X+T+Y+X
                assert X+Y == Y+X
                assert T+U == U+T
                assert U == (T*(len(U)//len(T)+1))[:len(U)]
                assert phase(U) == phase(T)
                runs += 1
    print('commuting pairs', pairs, 'same-phase runs', runs)


if __name__ == '__main__':
    check()
