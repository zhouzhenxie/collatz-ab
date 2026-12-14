"""Exact tests on finite integer paths sharing a rational comparison orbit.

This tests the carry and residue identities, not the existence of any
infinite positive integer orbit or the asymptotic progression estimate.
"""
from itertools import product
from math import gcd

if not __debug__:
    raise SystemExit("Run with assertions enabled")

params = ((81, 64, 4), (243, 128, 27))
words = vertices = cells = rectangles = states = 0
for length in range(1, 10):
    for word in product((0, 1), repeat=length):
        P, D, t = [1], [1], 0
        for letter in word*2:
            p, d, add = params[letter]
            t = p*t+add*D[-1]
            P.append(p*P[-1])
            D.append(d*D[-1])
        g = gcd(t, P[-1]-D[-1])
        c, b = t//g, (P[-1]-D[-1])//g
        assert b > 1 and gcd(b, 6) == 1
        # R = m D_last / b, exact offset c/b, integer n_0.
        m = b+(c*pow(D[-1], -1, b)) % b
        assert gcd(m, b) == 1
        n, rem = divmod(m*D[-1]-c, b)
        assert not rem and n > 0
        a = [c]
        xs = [n]
        for letter in word*2:
            p, d, add = params[letter]
            x, r = divmod(p*xs[-1]+add, d)
            y, s = divmod(p*a[-1]-add*b, d)
            assert not r and not s
            assert 115*y >= 27*b and 17*y <= 4*b
            assert a[-1] % 2 == letter and (y % 3 == 0) == bool(letter)
            assert d*(4*b-17*y) == p*(4*b-17*a[-1])-letter*b
            xs.append(x)
            a.append(y)
        assert a[0] == a[length] == a[-1]
        period = a.index(c, 1)
        assert all(w == word[i % period] for i, w in enumerate(word))
        states += period
        # At each cycle state, check the ternary progression and reverse coding.
        prec = 1
        while prec < b:
            prec *= 3
        mod = prec*prec
        for i in range(period):
            idx, u, v, t = i, 1, 1, 0
            while u < mod:
                idx = (idx-1) % period
                letter = word[idx]
                p, d, _ = params[letter]
                t = u*letter+d*t
                u, v = u*p, v*d
            hit = (4-17*a[i]*pow(b, -1, mod)) % mod
            assert 0 <= a[i] < prec and (hit*v+t) % mod == 0
        N = 2*length
        q = {}
        for i in range(N+1):
            for j in range(i, N+1):
                z = m*P[i]*(D[-1]//D[j])
                assert gcd(z, b) == 1
                q[i, j] = z//b
                assert q[i, j] == xs[i]//(D[j]//D[i])
                vertices += 1
        zero = set()
        for i in range(N):
            p = params[word[i % length]][0]
            for j in range(i, N):
                cells += 1
                d = params[word[j % length]][1]
                if d*q[i+1, j+1] == p*q[i, j]:
                    zero.add((i, j))
        for i, col in zero:
            j = col+1
            for end in range(i+1, j):
                if (end-1, col) not in zero:
                    break
                for start in range(j-1, end-1, -1):
                    if any((r, start) not in zero for r in range(i, end)):
                        break
                    mult = max(P[end-1]//P[i]*(D[j]//D[start]),
                               P[end]//P[i]*(D[j]//D[start+1]))
                    assert 64**max(end-i, j-start) <= mult < b
                    rectangles += 1
        words += 1

assert rectangles
print("Words, cycle states, vertices, cells, zero rectangles",
      words, states, vertices, cells, rectangles)

# Both alignment inequalities, using shortest edit paths on small words.
from math import lcm
from fractions import Fraction

def distance(v, w):
    row = list(range(len(w)+1))
    for x in v:
        nxt = [row[0]+1]
        for j, y in enumerate(w):
            nxt.append(min(row[j]+(x != y), row[j+1]+1, nxt[j]+1))
        row = nxt
    return row[-1]

def parameters(word):
    p, d, t = 1, 1, 0
    for bit in word:
        u, v, a = params[bit]
        p, d, t = u*p, v*d, u*t+d*a
    b = (p-d)//gcd(p-d, t)
    x = (-t*pow(p, -1, d)) % d
    assert x > 0
    return b, x, d.bit_length()-1, 4*len(word)+sum(word)

samples = {w: parameters(w) for n in range(1, 7)
           for w in product((0, 1), repeat=n)}
r0 = Fraction(23, 175)
assert 2**1584 < 3**1000 and r0 == (5*Fraction(1584,1000)-7)/7
series = [sum((1+r0)**i for i in range(d+1)) for d in range(7)]
edits = ham = 0
for u, (a, x, e, _) in samples.items():
    for v, (b, _, _, j) in samples.items():
        d = distance(u, v)
        # The RHS increases with both arguments. Round A down to full bits.
        A0 = (b*(x+1)).bit_length()-1
        assert e+7 <= (A0+7)*series[d]
        edits += 1
        if a == b:
            if u == v or len(u) != len(v):
                continue
            d = sum(x != y for x, y in zip(u, v))
            ham += 1
        assert 3**max(0, j-5*d)*1955**(d+1) <= max(1955, lcm(a,b))**(d+1)
print("Edit alignments, equal-denominator Hamming tests", edits, ham)
