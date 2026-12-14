"""Exact local checks for the joint run and branch bound. No asymptotic test."""
from fractions import Fraction as Q
from itertools import product

def v3(x):
    assert x
    v = 0
    while not x % 3:
        v += 1
        x //= 3
    return v

# Multiply each shifted coordinate by 17 throughout.
offset = {"A": 127, "B": 0}
rules = {"A": (81, 64, 4), "B": (243, 128, 27)}
C = 115 * 49
counts = [0, 0, 0, 0]
for length in range(1, 11):
    for word in product("AB", repeat=length):
        P, D, R = [1], [1], 0
        ends = [0]
        roots = []
        for i, a in enumerate(word):
            p, d, t = rules[a]
            R = p * R + t * D[-1]
            P.append(P[-1] * p)
            D.append(D[-1] * d)
            if i and word[i-1] == a == "B":
                roots.append(i)
            if i+1 == length or word[i+1] != a:
                ends.append(i+1)
        # Realize both equality and excess in the first-run valuation.
        n0 = -R * pow(P[-1], -1, D[-1]) % D[-1]
        for excess in (0, 2):
            n = n0
            while v3(17*127*(115*n+27) + offset[word[0]]) != excess:
                n += D[-1]
            counts[0] += 1
            X = [127*(115*n+27)]
            for a in word:
                p, d, t = rules[a]
                n, rem = divmod(p*n+t, d)
                assert not rem
                X.append(127*(115*n+27))
                c = offset[a]
                assert d*(17*X[-1]+c) == p*(17*X[-2]+c)
                assert (17*X[-1]+127-c) % 3
            for k, j in enumerate(ends[1:]):
                c = offset[word[j-1]]
                v = v3(17*X[j]+c)
                q = v3(P[j]//P[ends[k]])
                assert v == q + (excess if k == 0 else 0)
                counts[1] += 1
                for i in ends[1:k+1]:
                    p, d = P[j]//P[i], D[j]//D[i]
                    assert v <= v3(p)
                    # Reverse the interval, with the end shift. The inner
                    # sum equals H_W, obtained here by summing over A sites.
                    H = sum((D[l]//D[i])*(P[j]//P[l+1])
                            for l in range(i, j) if word[l] == "A")
                    z = Q(17*127*H+d*c, 17*p)
                    assert X[i]+z == Q(d*(17*X[j]+c), 17*p)
                    assert 0 <= z <= Q(127, 17)
                    assert (17*(p//3**v)) % z.denominator == 0
                    counts[2] += 1
                    if word[i] == "A":  # Includes every possible marked start.
                        assert z > 0 and z.numerator % 2 and z.denominator % 2
                if k and j < length and word[j] == "A":
                    for r in roots:
                        if r < j:
                            U = C*(P[j]//P[r])
                            assert v3(U) != v
                            assert v3(X[j]-U) == min(v, v3(U))
                            counts[3] += 1
assert counts == [4092, 20480, 46080, 7280]
print("Run checks (paths, ends, intervals, BB targets)", *counts)
